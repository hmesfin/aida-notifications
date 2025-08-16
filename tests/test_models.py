from django.contrib.auth import get_user_model
from django.test import TestCase

from aida_notifications.models import NotificationBatch, NotificationLog, NotificationPreference, NotificationTemplate

User = get_user_model()


class NotificationTemplateTestCase(TestCase):

    def setUp(self):
        self.email_template = NotificationTemplate.objects.create(
            name='test_email',
            channel=NotificationTemplate.CHANNEL_EMAIL,
            subject='Hello {{ name }}',
            body_template='Dear {{ name }}, this is a test.',
            html_template='<p>Dear {{ name }}, this is a test.</p>',
        )

        self.sms_template = NotificationTemplate.objects.create(
            name='test_sms',
            channel=NotificationTemplate.CHANNEL_SMS,
            body_template='Hi {{ name }}, your code is {{ code }}.',
        )

    def test_template_creation(self):
        self.assertEqual(self.email_template.name, 'test_email')
        self.assertEqual(self.email_template.channel, NotificationTemplate.CHANNEL_EMAIL)
        self.assertTrue(self.email_template.is_active)

    def test_template_render(self):
        context = {'name': 'John'}
        rendered = self.email_template.render(context)

        self.assertEqual(rendered['subject'], 'Hello John')
        self.assertEqual(rendered['body'], 'Dear John, this is a test.')
        self.assertEqual(rendered['html_body'], '<p>Dear John, this is a test.</p>')

    def test_sms_template_render(self):
        context = {'name': 'Jane', 'code': '123456'}
        rendered = self.sms_template.render(context)

        self.assertEqual(rendered['body'], 'Hi Jane, your code is 123456.')
        self.assertNotIn('subject', rendered)


class NotificationLogTestCase(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
        )

        self.template = NotificationTemplate.objects.create(
            name='test_template',
            channel=NotificationTemplate.CHANNEL_EMAIL,
            subject='Test Subject',
            body_template='Test body',
        )

        self.log = NotificationLog.objects.create(
            template=self.template,
            user=self.user,
            channel=NotificationTemplate.CHANNEL_EMAIL,
            recipient='test@example.com',
            subject='Test Subject',
            body='Test body',
        )

    def test_log_creation(self):
        self.assertEqual(self.log.status, NotificationLog.STATUS_PENDING)
        self.assertEqual(self.log.recipient, 'test@example.com')
        self.assertEqual(self.log.attempts, 0)

    def test_mark_sent(self):
        self.log.mark_sent('msg_123')
        self.log.refresh_from_db()

        self.assertEqual(self.log.status, NotificationLog.STATUS_SENT)
        self.assertEqual(self.log.provider_message_id, 'msg_123')
        self.assertIsNotNone(self.log.sent_at)

    def test_mark_failed(self):
        error_msg = 'Connection refused'
        self.log.mark_failed(error_msg)
        self.log.refresh_from_db()

        self.assertEqual(self.log.status, NotificationLog.STATUS_FAILED)
        self.assertEqual(self.log.error_message, error_msg)


class NotificationPreferenceTestCase(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
        )

    def test_preference_creation(self):
        pref = NotificationPreference.objects.create(
            user=self.user,
            email_address='alt@example.com',
            phone_number='+1234567890',
        )

        self.assertTrue(pref.email_enabled)
        self.assertTrue(pref.sms_enabled)
        self.assertEqual(pref.email_address, 'alt@example.com')
        self.assertEqual(pref.phone_number, '+1234567890')

    def test_preference_defaults(self):
        pref = NotificationPreference.objects.create(user=self.user)

        self.assertTrue(pref.email_enabled)
        self.assertTrue(pref.sms_enabled)
        self.assertEqual(pref.email_address, '')


class NotificationBatchTestCase(TestCase):

    def setUp(self):
        self.template = NotificationTemplate.objects.create(
            name='batch_template',
            channel=NotificationTemplate.CHANNEL_EMAIL,
            subject='Batch Email',
            body_template='This is a batch email.',
        )

        self.batch = NotificationBatch.objects.create(
            name='Test Batch',
            template=self.template,
            recipients_count=100,
        )

    def test_batch_creation(self):
        self.assertEqual(self.batch.status, NotificationBatch.STATUS_PENDING)
        self.assertEqual(self.batch.recipients_count, 100)
        self.assertEqual(self.batch.sent_count, 0)
        self.assertEqual(self.batch.failed_count, 0)

    def test_batch_status_update(self):
        self.batch.status = NotificationBatch.STATUS_PROCESSING
        self.batch.sent_count = 75
        self.batch.failed_count = 5
        self.batch.save()

        self.batch.refresh_from_db()
        self.assertEqual(self.batch.status, NotificationBatch.STATUS_PROCESSING)
        self.assertEqual(self.batch.sent_count, 75)
        self.assertEqual(self.batch.failed_count, 5)
