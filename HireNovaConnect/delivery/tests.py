import sys
from pathlib import Path
from urllib.parse import urlsplit

from django.test import TestCase
from django.urls import reverse
from django.contrib.sessions.backends.db import SessionStore

STREAMLIT_APP_DIR = str(Path(__file__).resolve().parents[2] / 'streamlit_app')
sys.path.insert(0, STREAMLIT_APP_DIR)
from common import authenticate_user, create_account, create_django_login_url

from .models import Job, SavedJob, User


class StreamlitSignupLoginFlowTests(TestCase):
    def test_new_account_opens_jobseeker_portal(self):
        created, message = create_account(
            'streamlit-jobseeker',
            'secret-password',
            'streamlit-jobseeker@example.com',
            '1234567890',
            'Test address',
        )
        self.assertTrue(created, message)

        customer = authenticate_user('streamlit-jobseeker', 'secret-password')
        self.assertIsNotNone(customer)

        login_url = create_django_login_url(customer)
        response = self.client.get(urlsplit(login_url).path)

        self.assertRedirects(response, reverse('jobseeker_home'))
        self.assertEqual(self.client.session['username'], 'streamlit-jobseeker')


class UserPasswordTests(TestCase):
    def test_password_is_hashed_and_can_be_verified(self):
        customer = User(
            username='new-user',
            password='',
            email='new-user@example.com',
            phone='1234567890',
            address='Test address',
        )
        customer.set_password('secret-password')
        customer.save()

        self.assertNotEqual(customer.password, 'secret-password')
        self.assertTrue(customer.check_password('secret-password'))
        self.assertFalse(customer.check_password('wrong-password'))

    def test_legacy_plaintext_password_is_rehashed_on_successful_login(self):
        customer = User.objects.create(
            username='legacy-user',
            password='legacy-password',
            email='legacy-user@example.com',
            phone='1234567890',
            address='Test address',
        )

        self.assertTrue(customer.check_password('legacy-password'))
        customer.refresh_from_db()
        self.assertNotEqual(customer.password, 'legacy-password')
        self.assertTrue(customer.check_password('legacy-password'))


class StreamlitLoginHandoffTests(TestCase):
    def create_handoff_session(self, username):
        handoff_session = SessionStore()
        handoff_session['_streamlit_handoff_username'] = username
        handoff_session.set_expiry(60)
        handoff_session.save()
        return handoff_session.session_key

    def test_handoff_logs_in_jobseeker_once(self):
        customer = User.objects.create(
            username='jobseeker',
            password='password',
            email='jobseeker@example.com',
            phone='1234567890',
            address='Test address',
        )
        session_key = self.create_handoff_session(customer.username)
        url = reverse('streamlit_login_handoff', args=[session_key])

        response = self.client.get(url)

        self.assertRedirects(response, reverse('jobseeker_home'))
        self.assertEqual(self.client.session['username'], customer.username)
        self.assertEqual(self.client.get(url).status_code, 400)

    def test_handoff_redirects_admin_to_admin_home(self):
        admin = User.objects.create(
            username='admin',
            password='password',
            email='admin@example.com',
            phone='1234567890',
            address='Test address',
        )
        session_key = self.create_handoff_session(admin.username)

        response = self.client.get(
            reverse('streamlit_login_handoff', args=[session_key])
        )

        self.assertRedirects(response, reverse('admin_home'))

    def test_handoff_rejects_expired_session(self):
        session_key = self.create_handoff_session('jobseeker')
        handoff_session = SessionStore(session_key=session_key)
        handoff_session.set_expiry(-1)
        handoff_session.save()

        response = self.client.get(
            reverse('streamlit_login_handoff', args=[session_key])
        )

        self.assertEqual(response.status_code, 400)


class RemoveSavedJobTests(TestCase):
    def setUp(self):
        self.customer = User.objects.create(
            username='saved-user',
            password='password',
            email='saved-user@example.com',
            phone='1234567890',
            address='Test address',
        )
        self.other_customer = User.objects.create(
            username='other-user',
            password='password',
            email='other-user@example.com',
            phone='1234567890',
            address='Test address',
        )
        self.job = Job.objects.create(
            job_title='Django Developer',
            company_name='Example Corp',
            job_description='Build web applications.',
            job_role='Backend Developer',
            required_skills='Python, Django',
            experienced_required='2+ years',
            job_location='Remote',
            employement_type='FULL-TIME',
            salary='50000',
            no_of_openings=1,
            application_deadline='2026-12-31',
        )
        session = self.client.session
        session['username'] = self.customer.username
        session.save()

    def test_remove_owned_saved_job(self):
        saved_job = SavedJob.objects.create(
            customer=self.customer,
            job=self.job,
        )

        response = self.client.post(
            reverse('remove_saved_job', args=[saved_job.id]),
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Saved job removed.')
        self.assertFalse(SavedJob.objects.filter(id=saved_job.id).exists())

    def test_remove_missing_saved_job_returns_to_saved_jobs(self):
        response = self.client.post(
            reverse('remove_saved_job', args=[999]),
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            'This saved job is no longer available in your saved jobs.',
        )

    def test_cannot_remove_another_users_saved_job(self):
        saved_job = SavedJob.objects.create(
            customer=self.other_customer,
            job=self.job,
        )

        response = self.client.post(
            reverse('remove_saved_job', args=[saved_job.id]),
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(SavedJob.objects.filter(id=saved_job.id).exists())
        self.assertContains(
            response,
            'This saved job is no longer available in your saved jobs.',
        )


class JobFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create(
            username='admin',
            password='password',
            email='admin@example.com',
            phone='1234567890',
            address='Test address',
        )

    def job_data(self, **overrides):
        data = {
            'job_title': 'Django Developer',
            'company_name': 'Example Corp',
            'job_description': 'Build and maintain web applications.',
            'job_role': 'Backend Developer',
            'required_skills': 'Python, Django',
            'experienced_required': '2+ years',
            'job_location': 'Remote',
            'employement_type': 'FULL-TIME',
            'salary': '50000',
            'no_of_openings': '3',
            'application_deadline': '2026-12-31',
            'apply_link': 'https://example.com/jobs/1',
            'company_logo': '',
            'job_status': 'ACTIVE',
        }
        data.update(overrides)
        return data

    def test_signin_and_signout(self):
        response = self.client.post(reverse('signin'), {
            'username': 'admin',
            'password': 'password',
        })
        self.assertRedirects(response, reverse('admin_home'))
        self.assertEqual(self.client.session['username'], self.user.username)

        response = self.client.get(reverse('signout'))
        self.assertRedirects(response, reverse('open_signin'))
        self.assertNotIn('username', self.client.session)

    def test_add_job_uses_model_field_names(self):
        response = self.client.post(reverse('add_job'), self.job_data())
        self.assertRedirects(response, reverse('show_job'))
        job = Job.objects.get()
        self.assertEqual(job.no_of_openings, 3)
        self.assertEqual(job.employement_type, 'FULL-TIME')

    def test_update_job_saves_changes(self):
        job = Job.objects.create(
            job_title='Old title',
            company_name='Example Corp',
            job_description='Old description',
            job_role='Old role',
            required_skills='Old skill',
            experienced_required='1 year',
            job_location='Delhi',
            employement_type='FULL-TIME',
            salary='30000',
            no_of_openings=1,
            application_deadline='2026-12-31',
            apply_link='',
            company_logo='',
            job_status='ACTIVE',
        )
        response = self.client.post(
            reverse('update_job', args=[job.id]),
            self.job_data(job_title='Updated title'),
        )
        self.assertRedirects(response, reverse('show_job'))
        job.refresh_from_db()
        self.assertEqual(job.job_title, 'Updated title')

    def test_manage_job_route_renders(self):
        job = Job.objects.create(
            job_title='Django Developer',
            company_name='Example Corp',
            job_description='Description',
            job_role='Developer',
            required_skills='Python',
            experienced_required='1 year',
            job_location='Remote',
            employement_type='FULL-TIME',
            salary='40000',
            no_of_openings=2,
            application_deadline='2026-12-31',
            apply_link='',
            company_logo='',
            job_status='ACTIVE',
        )
        response = self.client.get(reverse('manage_job', args=[job.id]))
        self.assertEqual(response.status_code, 200)
