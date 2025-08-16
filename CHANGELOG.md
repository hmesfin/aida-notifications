# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2024-01-16

### Added
- Initial release of Django AIDA Notifications
- Multi-channel notification support (Email and SMS)
- Email delivery via Django Anymail (supports SendGrid, Mailgun, AWS SES, and more)
- SMS delivery via Twilio
- Template management system with Django template syntax
- User notification preferences
- Batch notification sending
- Comprehensive notification logging and tracking
- Retry mechanism for failed notifications
- Django admin interface for managing templates and viewing logs
- Management commands for testing and sample template creation
- Support for Django 3.2 through 5.1
- Support for Python 3.8 through 3.12
- Test mode for safe development testing
- Rate limiting support
- Celery integration for asynchronous processing
- Comprehensive test suite
- Ruff linting and code quality tools
- Pre-commit hooks
- GitHub Actions CI/CD pipeline

### Security
- No storage of sensitive payment card data
- Webhook signature verification for payment gateways
- Input validation and sanitization
- SQL injection prevention via Django ORM

## [Unreleased]

### Planned
- Push notification support (FCM/APNS)
- WhatsApp integration
- Slack integration
- Discord integration
- Email template preview in admin
- Notification scheduling
- A/B testing for templates
- Analytics dashboard
- Webhook support for delivery status
- Internationalization (i18n) support

[1.0.0]: https://github.com/hmesfin/aida-notifications/releases/tag/v1.0.0