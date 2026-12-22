from django.conf import settings
from django.test import TestCase
from django.urls import reverse


class CoreSetupTests(TestCase):
    """Tests for Week 1 StudioFlow initialization and configuration."""

    def test_required_apps_registered(self):
        required_apps = [
            'core',
            'accounts',
            'services',
            'staff',
            'appointments',
            'customers',
            'admin_management',
        ]
        for app in required_apps:
            self.assertIn(app, settings.INSTALLED_APPS)

    def test_sqlite_database_configured(self):
        self.assertEqual(
            settings.DATABASES['default']['ENGINE'],
            'django.db.backends.sqlite3',
        )

    def test_home_page_success_path(self):
        response = self.client.get(reverse('core:home'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/home.html')
        self.assertTemplateUsed(response, 'base.html')
        self.assertContains(response, 'StudioFlow')
        self.assertContains(response, 'name="viewport"')

    def test_unknown_route_returns_404(self):
        response = self.client.get('/invalid-route-check/')
        self.assertEqual(response.status_code, 404)

    def test_admin_requires_authentication(self):
        response = self.client.get('/admin/')
        self.assertEqual(response.status_code, 302)
        self.assertIn('/admin/login/', response.url)
