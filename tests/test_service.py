from unittest.mock import MagicMock, patch

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings

from aida_notifications.models import NotificationLog, NotificationPreference, NotificationTemplate
from aida_notifications.service import NotificationService

User = get_user_model()


class NotificationServiceTestCase(TestCase):

    def setUp(self):
        self.service = NotificationService()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            first_name='Test',
            last_name='User',
        )

        self.email_template = NotificationTemplate.objects.create(
            name='welcome_email',
            channel=NotificationTemplate.CHANNEL_EMAIL,
            subject='Welcome {{ user.first_name }}!',
            body_template='Hello {{ user.first_name }}, welcome!',
            html_template='<p>Hello {{ user.first_name }}, welcome!</p>',
        )

        self.sms_template = NotificationTemplate.objects.create(
            name='verify_sms',
            channel=NotificationTemplate.CHANNEL_SMS,
            body_template='Your code is {{ code }}',
        )

    @patch('aida_notifications.backends.email.AnymailMessage')
    def test_send_email_with_template(self, mock_anymail):
        mock_msg = MagicMock()
        mock_anymail.return_value = mock_msg
        mock_msg.anymail_status = {'message_id': 'test_123'}

        log = self.service.send_email(
            recipient=self.user,
            template_name='welcome_email',
            context={'user': self.user},
            subject='',
            body='',
        )

        self.assertIsNotNone(log)
        self.assertEqual(log.channel, NotificationTemplate.CHANNEL_EMAIL)
        self.assertEqual(log.subject, 'Welcome Test!')
        self.assertEqual(log.body, 'Hello Test, welcome!')

    @patch('aida_notifications.backends.email.AnymailMessage')
    def test_send_email_without_template(self, mock_anymail):
        mock_msg = MagicMock()
        mock_anymail.return_value = mock_msg
        mock_msg.anymail_status = {'message_id': 'test_456'}

        log = self.service.send_email(
            recipient='custom@example.com',
            subject='Custom Subject',
            body='Custom body text',
            html_body='<p>Custom HTML</p>',
        )

        self.assertIsNotNone(log)
        self.assertEqual(log.recipient, 'custom@example.com')
        self.assertEqual(log.subject, 'Custom Subject')
        self.assertEqual(log.body, 'Custom body text')
        self.assertEqual(log.html_body, '<p>Custom HTML</p>')

    @patch('aida_notifications.backends.sms.Client')
    def test_send_sms_with_template(self, mock_twilio_client):
        mock_client = MagicMock()
        mock_twilio_client.return_value = mock_client
        mock_message = MagicMock()
        mock_message.sid = 'SM123'
        mock_message.status = 'sent'
        mock_client.messages.create.return_value = mock_message

        NotificationPreference.objects.create(
            user=self.user,
            phone_number='+1234567890',
        )

        log = self.service.send_sms(
            recipient=self.user,
            template_name='verify_sms',
            context={'code': '123456'},
            body='',
        )

        self.assertIsNotNone(log)
        self.assertEqual(log.channel, NotificationTemplate.CHANNEL_SMS)
        self.assertEqual(log.body, 'Your code is 123456')

    @patch('aida_notifications.backends.sms.Client')
    def test_send_sms_without_template(self, mock_twilio_client):
        mock_client = MagicMock()
        mock_twilio_client.return_value = mock_client
        mock_message = MagicMock()
        mock_message.sid = 'SM456'
        mock_message.status = 'sent'
        mock_client.messages.create.return_value = mock_message

        log = self.service.send_sms(
            recipient='+9876543210',
            body='Direct SMS message',
        )

        self.assertIsNotNone(log)
        self.assertEqual(log.recipient, '+9876543210')
        self.assertEqual(log.body, 'Direct SMS message')

    def test_user_preferences_respected(self):
        pref = NotificationPreference.objects.create(
            user=self.user,
            email_enabled=False,
            sms_enabled=True,
        )

        log = self.service.send_email(
            recipient=self.user,
            subject='Test',
            body='Test',
        )

        self.assertIsNone(log)

    @patch('aida_notifications.backends.email.AnymailMessage')
    @patch('aida_notifications.backends.sms.Client')
    def test_send_batch(self, mock_twilio_client, mock_anymail):
        mock_msg = MagicMock()
        mock_anymail.return_value = mock_msg
        mock_msg.anymail_status = {'message_id': 'batch_123'}

        users = []
        for i in range(5):
            users.append(User.objects.create_user(
                username=f'user{i}',
                email=f'user{i}@example.com',
            ))

        batch = self.service.send_batch(
            recipients=users,
            template_name='welcome_email',
            channel=NotificationTemplate.CHANNEL_EMAIL,
            context={'site_name': 'TestSite'},
        )

        self.assertEqual(batch.recipients_count, 5)
        self.assertEqual(batch.template, self.email_template)
        self.assertEqual(batch.status, 'completed')

    @override_settings(AIDA_NOTIFICATIONS={'TEST_MODE': True, 'TEST_MODE_RECIPIENTS': {'email': ['test@test.com']}})
    def test_test_mode(self):
        log = self.service.send_email(
            recipient='real@example.com',
            subject='Test',
            body='Test',
        )

        self.assertIsNotNone(log)
        self.assertEqual(log.status, NotificationLog.STATUS_SENT)
