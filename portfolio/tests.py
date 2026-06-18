import shutil
import tempfile
from datetime import date
from pathlib import Path

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Achievement, Profile


TEST_MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=TEST_MEDIA_ROOT)
class PortfolioTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEST_MEDIA_ROOT, ignore_errors=True)

    def setUp(self):
        self.user = User.objects.create_user(username='teacher', password='secret12345')
        self.other_user = User.objects.create_user(username='other', password='secret12345')

    def _certificate_file(self, name='certificate.pdf', content=b'%PDF-1.4 test file'):
        return SimpleUploadedFile(name, content, content_type='application/pdf')

    def _image_file(self, name='avatar.gif'):
        return SimpleUploadedFile(
            name,
            (
                b'GIF89a\x01\x00\x01\x00\x80\x00\x00'
                b'\x00\x00\x00\xff\xff\xff!\xf9\x04\x01\x00\x00\x00\x00,'
                b'\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;'
            ),
            content_type='image/gif',
        )

    def test_profile_is_created_automatically(self):
        self.assertTrue(Profile.objects.filter(user=self.user).exists())

    def test_home_page_uses_pagination(self):
        for index in range(10):
            Achievement.objects.create(
                title=f'Achievement {index}',
                issuer='Учебный центр',
                date_received=date(2026, 1, min(index + 1, 28)),
                description='desc',
                certificate_file=self._certificate_file(name=f'certificate_{index}.pdf'),
                owner=self.user,
            )

        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['achievements']), 9)
        self.assertTrue(response.context['page_obj'].has_next())

    def test_add_achievement_rejects_invalid_file_extension(self):
        self.client.login(username='teacher', password='secret12345')

        response = self.client.post(
            reverse('add_achievement'),
            {
                'title': 'Invalid file',
                'issuer': 'Учебный центр',
                'date_received': '2026-01-01',
                'description': 'desc',
                'certificate_file': SimpleUploadedFile('malware.exe', b'boom', content_type='application/octet-stream'),
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Разрешены только файлы форматов')
        self.assertEqual(Achievement.objects.count(), 0)

    def test_add_achievement_rejects_fake_pdf(self):
        self.client.login(username='teacher', password='secret12345')

        response = self.client.post(
            reverse('add_achievement'),
            {
                'title': 'Fake PDF',
                'issuer': 'Учебный центр',
                'date_received': '2026-01-01',
                'description': 'desc',
                'certificate_file': SimpleUploadedFile('fake.pdf', b'not a real pdf', content_type='application/pdf'),
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Файл не является корректным PDF-документом')
        self.assertEqual(Achievement.objects.count(), 0)

    def test_profile_update_rejects_fake_avatar(self):
        self.client.login(username='teacher', password='secret12345')

        response = self.client.post(
            reverse('profile'),
            {
                'job_title': 'Преподаватель информационных дисциплин',
                'bio': 'Веду курсы по сетевым технологиям.',
                'avatar_color': '#2563eb',
                'avatar': SimpleUploadedFile('avatar.png', b'not a real image', content_type='image/png'),
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Загрузите правильное изображение')
        self.user.refresh_from_db()
        self.assertFalse(self.user.profile.avatar)

    def test_add_achievement_requires_login(self):
        response = self.client.get(reverse('add_achievement'))

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_edit_other_users_achievement_returns_404(self):
        achievement = Achievement.objects.create(
            title='Private',
            issuer='Учебный центр',
            date_received=date(2026, 1, 1),
            description='desc',
            certificate_file=self._certificate_file(),
            owner=self.other_user,
        )
        self.client.login(username='teacher', password='secret12345')

        response = self.client.get(reverse('edit_achievement', args=[achievement.pk]))

        self.assertEqual(response.status_code, 404)

    def test_delete_removes_uploaded_file(self):
        achievement = Achievement.objects.create(
            title='Delete me',
            issuer='Учебный центр',
            date_received=date(2026, 1, 1),
            description='desc',
            certificate_file=self._certificate_file(),
            owner=self.user,
        )
        file_path = Path(achievement.certificate_file.path)

        self.assertTrue(file_path.exists())
        achievement.delete()

        self.assertFalse(file_path.exists())

    def test_profile_update_supports_avatar_upload(self):
        self.client.login(username='teacher', password='secret12345')

        response = self.client.post(
            reverse('profile'),
            {
                'job_title': 'Преподаватель информационных дисциплин',
                'bio': 'Веду курсы по сетевым технологиям.',
                'avatar_color': '#2563eb',
                'avatar': self._image_file(),
            },
            follow=True,
        )

        self.user.refresh_from_db()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.user.profile.job_title, 'Преподаватель информационных дисциплин')
        self.assertEqual(self.user.profile.avatar_color, '#2563eb')
        self.assertTrue(self.user.profile.avatar.name.endswith('.gif'))

    def test_profile_update_supports_avatar_color_without_upload(self):
        self.client.login(username='teacher', password='secret12345')

        response = self.client.post(
            reverse('profile'),
            {
                'job_title': 'Преподаватель информационных дисциплин',
                'bio': 'Веду курсы по сетевым технологиям.',
                'avatar_color': '#db2777',
            },
            follow=True,
        )

        self.user.refresh_from_db()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.user.profile.avatar_color, '#db2777')

    def test_replacing_avatar_removes_old_file(self):
        profile = self.user.profile
        profile.avatar = self._image_file('old_avatar.gif')
        profile.save()
        old_path = Path(profile.avatar.path)

        profile.avatar = self._image_file('new_avatar.gif')
        profile.save()

        self.assertFalse(old_path.exists())

    def test_teacher_detail_page_shows_teacher_achievements(self):
        achievement = Achievement.objects.create(
            title='Teaching Excellence',
            issuer='Учебный центр',
            date_received=date(2026, 1, 1),
            description='desc',
            certificate_file=self._certificate_file(),
            owner=self.user,
        )

        response = self.client.get(reverse('teacher_detail', args=[self.user.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Teaching Excellence')
        self.assertContains(response, reverse('teachers'))

    def test_achievement_detail_page_is_available(self):
        achievement = Achievement.objects.create(
            title='Routing Mastery',
            issuer='Учебный центр',
            date_received=date(2026, 2, 1),
            description='Detailed achievement',
            certificate_file=self._certificate_file(),
            owner=self.user,
        )

        response = self.client.get(reverse('achievement_detail', args=[achievement.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Routing Mastery')
        self.assertContains(response, 'Detailed achievement')

    def test_teachers_search_filters_results(self):
        self.user.first_name = 'Nazar'
        self.user.save()
        self.other_user.first_name = 'Ivan'
        self.other_user.save()

        response = self.client.get(reverse('teachers'), {'search': 'Nazar'})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Nazar')
        self.assertNotContains(response, 'Ivan')

    def test_about_page_is_available(self):
        response = self.client.get(reverse('about'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Платформа достижений преподавателей')

    def test_signup_no_longer_creates_local_user(self):
        response = self.client.post(
            reverse('signup'),
            {
                'first_name': 'Nazar',
                'last_name': 'Yedige',
                'username': 'nazar',
                'email': 'nazar@example.com',
                'password1': 'StrongPass12345',
                'password2': 'StrongPass12345',
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='nazar').exists())
        self.assertContains(response, 'Для доступа войдите доменной учётной записью')

    def test_login_reports_pending_admin_approval(self):
        pending_user = User.objects.create_user(
            username='pending',
            password='secret12345',
            is_active=False,
        )

        response = self.client.post(
            reverse('login'),
            {
                'username': pending_user.username,
                'password': 'secret12345',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'ещё не подтверждена администратором')
