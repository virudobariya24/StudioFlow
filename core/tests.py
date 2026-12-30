from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone


class CoreSetupTests(TestCase):
    """Tests for Week 1 StudioFlow initialization, configuration, and user panel."""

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
        self.assertContains(response, '/static/css/style.css')

    def test_user_panel_pages_render_successfully(self):
        routes = [
            ('services:list', 'services/service_list.html'),
            ('staff:list', 'staff/staff_list.html'),
            ('appointments:index', 'appointments/appointments.html'),
            ('accounts:user_panel', 'accounts/user_panel.html'),
            ('core:about', 'core/about.html'),
            ('core:contact', 'core/contact.html'),
        ]
        for url_name, template in routes:
            response = self.client.get(reverse(url_name))
            self.assertEqual(response.status_code, 200)
            self.assertTemplateUsed(response, template)
            self.assertTemplateUsed(response, 'base.html')
            self.assertContains(response, 'About Us')
            self.assertContains(response, 'Contact Us')
            self.assertNotContains(response, 'Admin Panel')

        services_res = self.client.get(reverse('services:list'))
        self.assertContains(services_res, '₹2,499')
        self.assertNotContains(services_res, '$120')
        self.assertContains(services_res, reverse('services:detail', args=['portrait-photography-session']))

        staff_res = self.client.get(reverse('staff:list'))
        self.assertContains(staff_res, 'images/staff/aarav.svg')

    def test_service_detail_and_appointment_prefill(self):
        detail_url = reverse('services:detail', args=['brand-lookbook-shoot'])
        detail_res = self.client.get(detail_url)
        self.assertEqual(detail_res.status_code, 200)
        self.assertTemplateUsed(detail_res, 'services/service_detail.html')
        self.assertContains(detail_res, 'Brand Lookbook Shoot')
        self.assertContains(detail_res, '₹5,999')

        missing_res = self.client.get(reverse('services:detail', args=['does-not-exist']))
        self.assertEqual(missing_res.status_code, 404)

        prefill_res = self.client.get(reverse('appointments:index') + '?service=Brand+Lookbook+Shoot')
        self.assertEqual(prefill_res.status_code, 200)
        self.assertContains(prefill_res, 'Sign in to Book')

        User = get_user_model()
        user = User.objects.create_user(username='prefill@example.com', email='prefill@example.com', password='Password123!')
        self.client.force_login(user)
        auth_prefill_res = self.client.get(reverse('appointments:index') + '?service=Brand+Lookbook+Shoot')
        self.assertEqual(auth_prefill_res.status_code, 200)
        self.assertContains(auth_prefill_res, 'value="Brand Lookbook Shoot" selected')

    def test_contact_form_valid_and_invalid_submission(self):
        contact_url = reverse('core:contact')
        bad_res = self.client.post(
            contact_url,
            {'name': '', 'email': 'invalid', 'subject': '', 'message': ''},
        )
        self.assertEqual(bad_res.status_code, 200)
        self.assertContains(bad_res, 'Enter a valid email address.')

        good_res = self.client.post(
            contact_url,
            {
                'name': 'Viraj Dobariya',
                'email': 'viraj@example.com',
                'subject': 'Studio Booking Inquiry',
                'message': 'Looking to book a portrait session.',
            },
            follow=True,
        )
        self.assertEqual(good_res.status_code, 200)
        self.assertContains(good_res, 'Thank you, Viraj Dobariya!')

    def test_unauthenticated_user_cannot_book_appointment(self):
        future_date = (timezone.localdate() + timedelta(days=2)).isoformat()
        get_res = self.client.get(reverse('appointments:index'))
        self.assertEqual(get_res.status_code, 200)
        self.assertContains(get_res, 'Sign In to Book')

        post_res = self.client.post(
            reverse('appointments:index'),
            {
                'customer_name': 'Guest User',
                'customer_email': 'guest@example.com',
                'service_name': 'Portrait Photography Session',
                'preferred_date': future_date,
            },
        )
        self.assertEqual(post_res.status_code, 302)
        self.assertIn(reverse('accounts:login'), post_res.url)

    def test_appointment_request_valid_submission(self):
        User = get_user_model()
        user = User.objects.create_user(username='riya@example.com', email='riya@example.com', password='Password123!')
        self.client.force_login(user)

        future_date = (timezone.localdate() + timedelta(days=2)).isoformat()
        response = self.client.post(
            reverse('appointments:index'),
            {
                'customer_name': 'Riya Patel',
                'customer_email': 'riya@example.com',
                'service_name': 'Portrait Photography Session',
                'preferred_date': future_date,
                'notes': 'Natural light setup',
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Appointment request received for Riya Patel')

    def test_appointment_request_invalid_past_date_and_email(self):
        User = get_user_model()
        user = User.objects.create_user(username='tester@example.com', email='tester@example.com', password='Password123!')
        self.client.force_login(user)

        past_date = (timezone.localdate() - timedelta(days=1)).isoformat()
        response = self.client.post(
            reverse('appointments:index'),
            {
                'customer_name': '',
                'customer_email': 'not-an-email',
                'service_name': 'Portrait Photography Session',
                'preferred_date': past_date,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Preferred date cannot be in the past.')
        self.assertContains(response, 'Enter a valid email address.')

    def test_user_registration_login_and_otp_password_reset(self):
        # Invalid registration (bad mobile)
        bad_reg = self.client.post(
            reverse('accounts:register'),
            {
                'name': 'Viraj',
                'email': 'viraj@example.com',
                'mobile': '123',
                'password': 'StrongPass123!',
                'confirm_password': 'StrongPass123!',
            },
        )
        self.assertEqual(bad_reg.status_code, 200)
        self.assertContains(bad_reg, 'Enter a valid 10 to 14 digit mobile number.')

        # Valid registration redirects to login page
        good_reg = self.client.post(
            reverse('accounts:register'),
            {
                'name': 'Viraj Dobariya',
                'email': 'viraj@example.com',
                'mobile': '9876543210',
                'password': 'StrongPass123!',
                'confirm_password': 'StrongPass123!',
            },
            follow=True,
        )
        self.assertEqual(good_reg.status_code, 200)
        self.assertTemplateUsed(good_reg, 'accounts/login.html')
        self.assertContains(good_reg, 'Account created for Viraj Dobariya! Please sign in to continue.')

        # Test OTP forgot password flow
        forgot_res = self.client.post(
            reverse('accounts:forgot_password'),
            {'email': 'viraj@example.com'},
            follow=True,
        )
        self.assertEqual(forgot_res.status_code, 200)
        otp = self.client.session.get('reset_otp')
        self.assertTrue(otp)

        # Wrong OTP rejected
        wrong_otp = self.client.post(reverse('accounts:verify_otp'), {'otp': '000000'})
        self.assertEqual(wrong_otp.status_code, 200)
        self.assertContains(wrong_otp, 'Invalid OTP.')

        # Correct OTP redirects to reset password
        ok_otp = self.client.post(reverse('accounts:verify_otp'), {'otp': otp}, follow=True)
        self.assertEqual(ok_otp.status_code, 200)
        self.assertTemplateUsed(ok_otp, 'accounts/reset_password.html')

        # Reset password and sign in with new password
        reset_res = self.client.post(
            reverse('accounts:reset_password'),
            {'new_password': 'NewStrongPass456!', 'confirm_password': 'NewStrongPass456!'},
            follow=True,
        )
        self.assertEqual(reset_res.status_code, 200)
        self.assertContains(reset_res, 'Password reset successful!')

        login_res = self.client.post(
            reverse('accounts:login'),
            {'identifier': 'viraj@example.com', 'password': 'NewStrongPass456!'},
            follow=True,
        )
        self.assertEqual(login_res.status_code, 200)
        self.assertContains(login_res, 'Welcome back, Viraj Dobariya!')
        home_after_login = self.client.get(reverse('core:home'))
        self.assertContains(home_after_login, 'Viraj Dobariya')
        self.assertContains(home_after_login, 'My Profile')
        self.assertContains(home_after_login, 'My Appointments')
        self.assertContains(home_after_login, 'Logout')

        # My Profile view & edit + My Appointments pages work for logged-in user
        profile_res = self.client.get(reverse('accounts:profile'))
        self.assertEqual(profile_res.status_code, 200)
        self.assertContains(profile_res, '9876543210')

        bad_profile = self.client.post(
            reverse('accounts:profile'),
            {'name': 'Viraj D', 'email': 'viraj@example.com', 'mobile': '12'},
        )
        self.assertEqual(bad_profile.status_code, 200)
        self.assertContains(bad_profile, 'Enter a valid 10 to 14 digit mobile number.')

        edit_profile = self.client.post(
            reverse('accounts:profile'),
            {'name': 'Viraj D.', 'email': 'viraj@example.com', 'mobile': '9988776655'},
            follow=True,
        )
        self.assertEqual(edit_profile.status_code, 200)
        self.assertContains(edit_profile, 'Profile updated successfully.')
        self.assertContains(edit_profile, 'Viraj D.')
        self.assertContains(edit_profile, '9988776655')

        my_appts_res = self.client.get(reverse('appointments:my_appointments'))
        self.assertEqual(my_appts_res.status_code, 200)

    def test_user_panel_customization_save_and_reset(self):
        panel_url = reverse('accounts:user_panel')
        response = self.client.post(
            panel_url,
            {
                'theme': 'midnight',
                'accent': 'indigo',
                'density': 'compact',
                'show_tips': '',
            },
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'User Panel preferences saved.')
        self.assertContains(response, 'data-theme="midnight"')
        self.assertContains(response, 'data-accent="indigo"')
        self.assertContains(response, 'data-density="compact"')

        reset_response = self.client.post(
            panel_url,
            {'reset_prefs': '1'},
            follow=True,
        )
        self.assertEqual(reset_response.status_code, 200)
        self.assertContains(reset_response, 'Panel customization reset to defaults.')
        self.assertContains(reset_response, 'data-theme="warm"')

    def test_unknown_route_returns_404(self):
        response = self.client.get('/invalid-route-check/')
        self.assertEqual(response.status_code, 404)

    def test_admin_requires_authentication(self):
        response = self.client.get('/admin/')
        self.assertEqual(response.status_code, 302)
        self.assertIn('/admin/login/', response.url)

    def test_custom_admin_panel_permissions_and_customization(self):
        dashboard_url = reverse('admin_management:dashboard')
        login_url = reverse('admin_management:login')

        # Anonymous user is redirected to custom admin login without user navbar
        anon_res = self.client.get(dashboard_url)
        self.assertEqual(anon_res.status_code, 302)
        self.assertIn(login_url, anon_res.url)

        login_page = self.client.get(login_url)
        self.assertEqual(login_page.status_code, 200)
        self.assertNotContains(login_page, 'User Panel')

        # Invalid credentials show error on custom admin login
        bad_login = self.client.post(
            login_url,
            {'username': 'nobody', 'password': 'wrong'},
        )
        self.assertEqual(bad_login.status_code, 200)
        self.assertContains(bad_login, 'Invalid username or password.')

        # Non-staff user is denied access
        User = get_user_model()
        regular_user = User.objects.create_user(username='client1', password='Password123!')
        non_staff_login = self.client.post(
            login_url,
            {'username': 'client1', 'password': 'Password123!'},
        )
        self.assertEqual(non_staff_login.status_code, 200)
        self.assertContains(non_staff_login, 'You do not have staff permissions for the Admin Panel.')

        self.client.force_login(regular_user)
        non_staff_res = self.client.get(dashboard_url)
        self.assertEqual(non_staff_res.status_code, 302)

        # Staff user can sign in via custom login and customize the admin panel
        self.client.logout()
        User.objects.create_user(
            username='admin1',
            password='Password123!',
            is_staff=True,
        )
        staff_login = self.client.post(
            login_url,
            {'username': 'admin1', 'password': 'Password123!'},
            follow=True,
        )
        self.assertEqual(staff_login.status_code, 200)
        self.assertTemplateUsed(staff_login, 'admin_management/dashboard.html')
        self.assertContains(staff_login, 'weeklyBookingsChart')
        self.assertContains(staff_login, 'serviceShareChart')

        save_res = self.client.post(
            dashboard_url,
            {
                'theme': 'slate',
                'accent': 'emerald',
                'density': 'compact',
                'animations': 'off',
            },
            follow=True,
        )
        self.assertEqual(save_res.status_code, 200)
        self.assertContains(save_res, 'Admin Panel customization saved.')
        self.assertContains(save_res, 'data-theme="slate"')
        self.assertContains(save_res, 'data-accent="emerald"')
        self.assertContains(save_res, 'data-animations="off"')

        admin_subpages = [
            ('admin_management:services', 'admin_management/services.html'),
            ('admin_management:staff', 'admin_management/staff.html'),
            ('admin_management:appointments', 'admin_management/appointments.html'),
            ('admin_management:users', 'admin_management/users.html'),
        ]
        for url_name, template in admin_subpages:
            sub_res = self.client.get(reverse(url_name))
            self.assertEqual(sub_res.status_code, 200)
            self.assertTemplateUsed(sub_res, template)
            self.assertTemplateUsed(sub_res, 'admin_management/base_admin.html')
            self.assertContains(sub_res, 'admin-sidebar')
            self.assertNotContains(sub_res, 'site-header')
