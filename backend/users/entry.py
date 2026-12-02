"""Students enter with first name, last name, group and (usually) the teacher's code.
No password: the same name + group finds the same account again, so results add up."""
import random
import re
import unicodedata
from datetime import timedelta

from django.core.cache import cache
from django.db.models import Q
from django.utils import timezone
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import User, StudentGroup, EntrySettings, ExamCode
from .serializers import UserSerializer

NAME_RE = re.compile(r"^[^\W\d_]+(?:[ '\-][^\W\d_]+)*$", re.UNICODE)   # letters, spaces, - and '
APOSTROPHES = str.maketrans({c: "'" for c in "ʻʼ‘’`´ʹ"})
MAX_WRONG_CODES = 30            # per computer (IP) ...
WRONG_WINDOW = 10 * 60          # ... in 10 minutes


def clean_name(value):
    v = unicodedata.normalize('NFC', str(value or '')).translate(APOSTROPHES)
    v = ' '.join(v.split())
    return v


def nice(value):
    """'ali  VALIYEV' -> 'Ali Valiyev', "o'g'iloy" -> "O'g'iloy"."""
    return ' '.join(w[:1].upper() + w[1:].lower() for w in value.split(' '))


def name_key(first, last):
    return f"{first.lower()}|{last.lower()}"


def valid_code(code):
    code = str(code or '').strip()
    return bool(code) and ExamCode.objects.filter(code=code, expires_at__gt=timezone.now()).exists()


def client_ip(request):
    fwd = request.META.get('HTTP_X_FORWARDED_FOR', '')
    return (fwd.split(',')[0].strip() if fwd else request.META.get('REMOTE_ADDR', '')) or 'unknown'


class EntryInfoView(APIView):
    """What the sign-in page needs: the groups to choose from and whether a code is asked."""
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        groups = StudentGroup.objects.filter(is_active=True).values('id', 'name')
        return Response({'groups': list(groups), 'code_required': EntrySettings.get().code_required})


class StudentEntryView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        d = request.data
        first, last = clean_name(d.get('first_name')), clean_name(d.get('last_name'))
        errors = {}
        for field, v in (('first_name', first), ('last_name', last)):
            if len(v) < 2 or len(v) > 40 or not NAME_RE.match(v):
                errors[field] = 'Write your name in letters only (at least 2 letters).'

        group = None
        groups_exist = StudentGroup.objects.filter(is_active=True).exists()
        if groups_exist:
            try:
                group = StudentGroup.objects.get(pk=int(d.get('group')), is_active=True)
            except (TypeError, ValueError, StudentGroup.DoesNotExist):
                errors['group'] = 'Choose your group.'

        if EntrySettings.get().code_required:
            key = f'entry-wrong:{client_ip(request)}'
            if cache.get(key, 0) >= MAX_WRONG_CODES:
                return Response({'error': 'Too many wrong codes from this computer. Wait 10 minutes.'}, status=429)
            if not valid_code(d.get('code')):
                cache.set(key, cache.get(key, 0) + 1, WRONG_WINDOW)
                errors['code'] = 'This code is not valid. Ask your teacher for today\'s code.'
        if errors:
            return Response({'errors': errors, 'error': next(iter(errors.values()))}, status=400)

        first, last = nice(first), nice(last)
        k = name_key(first, last)
        # never hand out a teacher's or an admin's account
        user = (User.objects.filter(name_key=k, group=group, is_teacher=False, is_staff=False, is_superuser=False)
                .order_by('pk').first())
        if user is None:
            base = re.sub(r'[^a-z0-9]+', '.', unicodedata.normalize('NFKD', f'{first} {last}')
                          .encode('ascii', 'ignore').decode().lower()).strip('.') or 'student'
            if group:
                base += '.' + (re.sub(r'[^a-z0-9]+', '', group.name.lower()) or 'g')
            username = base[:140]
            while User.objects.filter(username=username).exists():
                username = f'{base[:140]}.{random.randint(100, 999)}'
            user = User(username=username, first_name=first, last_name=last, group=group, name_key=k)
            user.set_unusable_password()
            user.save()
        if not user.is_active:
            return Response({'error': 'This account is blocked. Ask your teacher.'}, status=403)
        token, _ = Token.objects.get_or_create(user=user)
        return Response({'token': token.key, 'user': UserSerializer(user).data})
