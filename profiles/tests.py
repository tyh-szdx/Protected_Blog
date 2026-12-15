from django.test import TestCase

# Create your tests here.

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from profiles.models import Profile
from profiles.forms import ProfileForm
from blogs.models import BlogPost
from follows.models import Follow


User = get_user_model()


class ProfileTestBase(TestCase):
    """Shared test data."""

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username='profileuser',
            password='TestPassword123!'
        )

        cls.other_user = User.objects.create_user(
            username='otherprofileuser',
            password='TestPassword123!'
        )

        cls.profile = Profile.objects.create(
            user=cls.user,
            bio='Original biography',
            location='Beijing',
            website='https://example.com'
        )


class ProfilePageTests(ProfileTestBase):
    """Test personal profile pages."""

    def test_profile_requires_login(self):
        response = self.client.get(
            reverse('profiles:profile')
        )
        self.assertEqual(response.status_code, 302)

    def test_profile_page_loads(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse('profiles:profile')
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'profileuser')

    def test_profile_auto_creation(self):
        self.client.force_login(self.other_user)

        response = self.client.get(
            reverse('profiles:profile')
        )

        self.assertEqual(response.status_code, 200)

        self.assertTrue(
            Profile.objects.filter(
                user=self.other_user
            ).exists()
        )

    def test_profile_post_count(self):
        BlogPost.objects.create(
            title='Profile Test Post 1',
            text='Content 1',
            owner=self.user
        )

        BlogPost.objects.create(
            title='Profile Test Post 2',
            text='Content 2',
            owner=self.user
        )

        self.client.force_login(self.user)

        response = self.client.get(
            reverse('profiles:profile')
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_posts'], 2)

    def test_follow_statistics(self):
        Follow.objects.create(
            follower=self.user,
            following=self.other_user
        )

        self.client.force_login(self.user)

        response = self.client.get(
            reverse('profiles:profile')
        )

        self.assertEqual(
            response.context['following_count'], 1
        )

        self.assertEqual(
            response.context['followers_count'], 0
        )


class EditProfileTests(ProfileTestBase):
    """Test profile editing."""

    def test_edit_profile_requires_login(self):
        response = self.client.get(
            reverse('profiles:edit_profile')
        )

        self.assertEqual(response.status_code, 302)

    def test_edit_profile_page_loads(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse('profiles:edit_profile')
        )

        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(
            response.context['form'],
            ProfileForm
        )

    def test_edit_profile_success(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('profiles:edit_profile'),
            {
                'bio': 'Updated biography',
                'location': 'Shanghai',
                'website': 'https://openai.com'
            }
        )

        self.assertEqual(response.status_code, 302)

        self.profile.refresh_from_db()

        self.assertEqual(
            self.profile.bio,
            'Updated biography'
        )

        self.assertEqual(
            self.profile.location,
            'Shanghai'
        )

        self.assertEqual(
            self.profile.website,
            'https://openai.com'
        )

    def test_invalid_website_is_rejected(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('profiles:edit_profile'),
            {
                'bio': 'Test biography',
                'location': 'Beijing',
                'website': 'not-a-valid-url'
            }
        )

        self.assertEqual(response.status_code, 200)

        self.profile.refresh_from_db()

        self.assertEqual(
            self.profile.website,
            'https://example.com'
        )

    def test_users_profiles_are_isolated(self):
        self.client.force_login(self.user)

        self.client.post(
            reverse('profiles:edit_profile'),
            {
                'bio': 'Changed by profileuser',
                'location': 'Shenzhen',
                'website': 'https://example.com'
            }
        )

        other_profile = Profile.objects.create(
            user=self.other_user,
            bio='Other user biography',
            location='Guangzhou'
        )

        other_profile.refresh_from_db()

        self.assertEqual(
            other_profile.bio,
            'Other user biography'
        )

        self.assertEqual(
            other_profile.location,
            'Guangzhou'
        )


class PublicProfileTests(ProfileTestBase):
    """Test public user profiles."""

    def test_public_profile_loads_without_login(self):
        response = self.client.get(
            reverse(
                'profiles:public_profile',
                args=[self.user.username]
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_public_profile_displays_user(self):
        response = self.client.get(
            reverse(
                'profiles:public_profile',
                args=[self.user.username]
            )
        )

        self.assertContains(response, 'profileuser')

    def test_public_profile_without_profile_record(self):
        response = self.client.get(
            reverse(
                'profiles:public_profile',
                args=[self.other_user.username]
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.context['profile'])

    def test_public_profile_post_count(self):
        BlogPost.objects.create(
            title='Public Test Post',
            text='Public content',
            owner=self.user
        )

        response = self.client.get(
            reverse(
                'profiles:public_profile',
                args=[self.user.username]
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_posts'], 1)

    def test_authenticated_user_following_status(self):
        Follow.objects.create(
            follower=self.other_user,
            following=self.user
        )

        self.client.force_login(self.other_user)

        response = self.client.get(
            reverse(
                'profiles:public_profile',
                args=[self.user.username]
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['is_following'])
