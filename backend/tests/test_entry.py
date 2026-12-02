"""Students enter with name + group + the teacher's code (no registration, no password)."""
from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIClient

from users.models import User, StudentGroup, EntrySettings


class EntryTests(TestCase):
    def setUp(self):
        cache.clear()
        self.teacher = User.objects.create_user('ustoz', password='TeacherPass1!', is_teacher=True,
                                                first_name='Ali', last_name='Valiyev')
        self.t = APIClient(); self.t.force_authenticate(self.teacher)
        self.g1 = StudentGroup.objects.create(name='IELTS-1')
        self.g2 = StudentGroup.objects.create(name='IELTS-2')
        self.code = self.t.post('/api/studio/entry/new-code/', {'hours': 3}, format='json').data['code']['code']

    def enter(self, first='Ali', last='Valiyev', group=None, code=None):
        return APIClient().post('/api/users/student-login/', {
            'first_name': first, 'last_name': last, 'group': (group or self.g1).pk,
            'code': self.code if code is None else code}, format='json')

    def test_info_for_the_sign_in_page(self):
        d = APIClient().get('/api/users/entry/').data
        self.assertEqual([g['name'] for g in d['groups']], ['IELTS-1', 'IELTS-2'])
        self.assertTrue(d['code_required'])

    def test_enter_and_come_back_to_the_same_account(self):
        r1 = self.enter('  ali ', 'VALIYEV')
        self.assertEqual(r1.status_code, 200, r1.data)
        self.assertEqual(r1.data['user']['display_name'], 'Ali Valiyev')
        self.assertEqual(r1.data['user']['group_name'], 'IELTS-1')
        r2 = self.enter('Ali', 'Valiyev')
        self.assertEqual(r1.data['user']['id'], r2.data['user']['id'])
        self.assertNotEqual(self.enter(group=self.g2).data['user']['id'], r1.data['user']['id'])   # other group

    def test_never_gives_a_teacher_account(self):
        r = self.enter('Ali', 'Valiyev')                    # same name as the teacher
        self.assertNotEqual(r.data['user']['id'], self.teacher.pk)
        self.assertFalse(r.data['user']['is_teacher'])

    def test_wrong_or_old_code(self):
        r = self.enter(code='0000' if self.code != '0000' else '1111')
        self.assertEqual(r.status_code, 400)
        self.assertIn('code', r.data['errors'])
        old = self.code
        self.code = self.t.post('/api/studio/entry/new-code/', {}, format='json').data['code']['code']
        self.assertEqual(self.enter(code=old).status_code, 400)          # a new code stops the old one
        self.assertEqual(self.enter().status_code, 200)

    def test_code_can_be_switched_off_for_practice(self):
        self.t.post('/api/studio/entry/', {'code_required': False}, format='json')
        self.assertFalse(EntrySettings.get().code_required)
        self.assertEqual(self.enter(code='').status_code, 200)

    def test_bad_names_and_missing_group(self):
        r = APIClient().post('/api/users/student-login/', {'first_name': 'A1', 'last_name': '', 'code': self.code}, format='json')
        self.assertEqual(set(r.data['errors']), {'first_name', 'last_name', 'group'})
        self.assertEqual(self.enter("O‘g‘iloy", "Qodirova").data['user']['display_name'], "O'g'iloy Qodirova")

    def test_many_wrong_codes_lock_the_computer(self):
        for _ in range(30):
            self.enter(code='x')
        self.assertEqual(self.enter().status_code, 429)

    def test_groups_are_managed_in_the_studio(self):
        self.assertEqual(self.t.post('/api/studio/groups/', {'name': 'ielts-1'}, format='json').status_code, 400)
        self.enter()
        self.t.delete(f'/api/studio/groups/{self.g1.pk}/')                  # has a student -> only hidden
        self.g1.refresh_from_db()
        self.assertFalse(self.g1.is_active)
        self.assertEqual([g['name'] for g in APIClient().get('/api/users/entry/').data['groups']], ['IELTS-2'])
        s = APIClient(); s.force_authenticate(User.objects.filter(is_teacher=False).first())
        self.assertEqual(s.get('/api/studio/groups/').status_code, 403)
