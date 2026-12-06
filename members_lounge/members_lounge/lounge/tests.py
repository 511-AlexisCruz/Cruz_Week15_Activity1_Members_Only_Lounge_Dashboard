from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class LoungeAuthTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('tester', password='Pass#12345')

    def test_logged_out_dashboard_redirects_to_login(self):
        response = self.client.get(reverse('dashboard'))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('dashboard')}")

    def test_login_page_loads(self):
        self.assertEqual(self.client.get(reverse('login')).status_code, 200)

    def test_wrong_password_stays_on_login(self):
        response = self.client.post(reverse('login'), {'username': 'tester', 'password': 'wrong'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid username or password')
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_good_login_lands_on_dashboard(self):
        response = self.client.post(reverse('login'), {'username': 'tester', 'password': 'Pass#12345'})
        self.assertRedirects(response, reverse('dashboard'))
        self.assertContains(self.client.get(reverse('dashboard')), 'Welcome back, tester')

    def test_next_redirect_blocks_external_sites(self):
        response = self.client.post(
            reverse('login'),
            {'username': 'tester', 'password': 'Pass#12345', 'next': 'https://evil.example.com/'},
        )
        self.assertRedirects(response, reverse('dashboard'))

    def test_logout_ends_session(self):
        self.client.login(username='tester', password='Pass#12345')
        response = self.client.post(reverse('logout'))
        self.assertRedirects(response, reverse('login'))
        self.assertRedirects(
            self.client.get(reverse('dashboard')),
            f"{reverse('login')}?next={reverse('dashboard')}",
        )

    def test_logout_rejects_get(self):
        self.client.login(username='tester', password='Pass#12345')
        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)
