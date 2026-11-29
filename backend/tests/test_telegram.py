"""Telegram messages must always be valid Markdown, or the teacher sees raw *stars*."""
import re
from unittest import mock

from django.test import TestCase
from django.utils import timezone

import notifications.telegram as tg
from listening.models import ListeningTest
from users.models import User
from writing.models import WritingTest, WritingAttempt


def balanced(text):
    return len(re.findall(r'(?<!\\)\*', text)) % 2 == 0 and len(re.findall(r'(?<!\\)_', text)) % 2 == 0


class TelegramTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('qobil_hoshimov', password='x')   # '_' as most generated logins

    def collect(self, fn, *args):
        sent = []
        with mock.patch.object(tg, '_send', side_effect=lambda *m: sent.append(m)):
            fn(*args)
        return sent[0]

    def test_names_and_titles_are_escaped(self):
        msg = self.collect(tg.notify_listening_group, self.user, [('My_Test, Part 1', 8, 10)], 8, 10, {})
        self.assertTrue(balanced(msg[0]))
        self.assertIn('qobil\\_hoshimov', msg[0])

    def test_writing_summary_and_full_essays(self):
        w = WritingTest.objects.create(title='W_1', task1_question='a', task2_question='b')
        a = WritingAttempt(user=self.user, test=w, task1_text='One', task2_text='')
        a.submitted_at = timezone.now()
        msg = self.collect(tg.notify_writing, self.user, a, {})
        self.assertTrue(balanced(msg[0]))
        self.assertIn('1 word ', msg[0])
        self.assertIn('NOT WRITTEN', msg[0])
        self.assertEqual(len(msg), 2)                       # summary + Task 1 text

    def test_violation_names_the_test(self):
        t = ListeningTest.objects.create(title='Practice Test 10.6, Part 1', audio_url='x')
        msg = self.collect(tg.notify_violation, self.user, 'listening', t.pk, 'tab_switch', 1)
        self.assertIn('Listening — Practice Test 10.6', msg[0])
        self.assertTrue(balanced(msg[0]))
