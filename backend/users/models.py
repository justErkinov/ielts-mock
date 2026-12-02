from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    phone = models.CharField(max_length=20, blank=True)
    is_teacher = models.BooleanField(
        default=False,
        help_text="Teachers can log into /admin to add tests and view results, "
                   "but cannot manage users or site settings."
    )

    # Students who enter with name + group (no password)
    group = models.ForeignKey('StudentGroup', on_delete=models.SET_NULL, null=True, blank=True, related_name='students')
    name_key = models.CharField(max_length=200, blank=True, db_index=True,
                                help_text="Normalised 'first|last' used to find the student again")

    def __str__(self):
        return self.username

    @property
    def display_name(self):
        name = self.get_full_name() or self.username
        return f"{name} ({self.group.name})" if self.group_id else name


class StudentGroup(models.Model):
    """A class / group students choose when they enter (e.g. 'IELTS-1', '11-A')."""
    name = models.CharField(max_length=60, unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class EntrySettings(models.Model):
    """One row: whether students need the teacher's code to enter."""
    code_required = models.BooleanField(default=True)

    @classmethod
    def get(cls):
        return cls.objects.get_or_create(pk=1)[0]


class ExamCode(models.Model):
    """The short code a teacher writes on the board for an exam. Valid until expires_at."""
    code = models.CharField(max_length=8)
    created_by = models.ForeignKey('User', on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.code
