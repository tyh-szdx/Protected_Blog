
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from follows.models import Follow
from notifications.models import Notification


User = get_user_model()


class FollowTestBase(TestCase):
    """Shared test data."""

    @classmethod
    def setUpTestData(cls):
        cls.user_a = User.objects.create_user(
            username='followuser_a',
            password='TestPassword123!'
        )

        cls.user_b = User.objects.create_user(
            username='followuser_b',
            password='TestPassword123!'
        )

        cls.user_c = User.objects.create_user(
            username='followuser_c',
            password='TestPassword123!'
        )


class FollowActionTests(FollowTestBase):
    """Test following and unfollowing."""

    def setUp(self):
        self.client.force_login(self.user_a)

    def test_follow_user(self):
        response = self.client.post(
            reverse(
                'follows:toggle_follow',
                args=[self.user_b.username]
            )
        )

        self.assertEqual(response.status_code, 302)

        self.assertTrue(
            Follow.objects.filter(
                follower=self.user_a,
                following=self.user_b
            ).exists()
        )

    def test_unfollow_user(self):
        Follow.objects.create(
            follower=self.user_a,
            following=self.user_b
        )

        response = self.client.post(
            reverse(
                'follows:toggle_follow',
                args=[self.user_b.username]
            )
        )

        self.assertEqual(response.status_code, 302)

        self.assertFalse(
            Follow.objects.filter(
                follower=self.user_a,
                following=self.user_b
            ).exists()
        )

    def test_self_follow_is_prevented(self):
        response = self.client.post(
            reverse(
                'follows:toggle_follow',
                args=[self.user_a.username]
            )
        )

        self.assertEqual(response.status_code, 302)

        self.assertFalse(
            Follow.objects.filter(
                follower=self.user_a,
                following=self.user_a
            ).exists()
        )

    def test_follow_requires_login(self):
        self.client.logout()

        response = self.client.post(
            reverse(
                'follows:toggle_follow',
                args=[self.user_b.username]
            )
        )

        self.assertEqual(response.status_code, 302)

    def test_get_request_cannot_toggle_follow(self):
        response = self.client.get(
            reverse(
                'follows:toggle_follow',
                args=[self.user_b.username]
            )
        )

        self.assertEqual(response.status_code, 405)

    def test_follow_nonexistent_user(self):
        response = self.client.post(
            reverse(
                'follows:toggle_follow',
                args=['nonexistent_user']
            )
        )

        self.assertEqual(response.status_code, 404)


class FollowListTests(FollowTestBase):
    """Test following and followers lists."""

    def setUp(self):
        self.client.force_login(self.user_a)

    def test_following_list(self):
        Follow.objects.create(
            follower=self.user_a,
            following=self.user_b
        )

        response = self.client.get(
            reverse(
                'follows:following_list',
                args=[self.user_a.username]
            )
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            len(response.context['people']),
            1
        )

        self.assertEqual(
            response.context['people'][0],
            self.user_b
        )

    def test_followers_list(self):
        Follow.objects.create(
            follower=self.user_b,
            following=self.user_a
        )

        response = self.client.get(
            reverse(
                'follows:followers_list',
                args=[self.user_a.username]
            )
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            len(response.context['people']),
            1
        )

        self.assertEqual(
            response.context['people'][0],
            self.user_b
        )

    def test_following_list_requires_login(self):
        self.client.logout()

        response = self.client.get(
            reverse(
                'follows:following_list',
                args=[self.user_a.username]
            )
        )

        self.assertEqual(response.status_code, 302)

    def test_followers_list_requires_login(self):
        self.client.logout()

        response = self.client.get(
            reverse(
                'follows:followers_list',
                args=[self.user_a.username]
            )
        )

        self.assertEqual(response.status_code, 302)

    def test_following_status_is_correct(self):
        Follow.objects.create(
            follower=self.user_a,
            following=self.user_b
        )

        response = self.client.get(
            reverse(
                'follows:following_list',
                args=[self.user_a.username]
            )
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            self.user_b.id,
            response.context['following_user_ids']
        )

    def test_users_follow_relationships_are_isolated(self):
        Follow.objects.create(
            follower=self.user_a,
            following=self.user_b
        )

        Follow.objects.create(
            follower=self.user_c,
            following=self.user_a
        )

        self.assertTrue(
            Follow.objects.filter(
                follower=self.user_a,
                following=self.user_b
            ).exists()
        )

        self.assertFalse(
            Follow.objects.filter(
                follower=self.user_a,
                following=self.user_c
            ).exists()
        )


class FollowNotificationTests(FollowTestBase):
    """Test follow notification integration."""

    def setUp(self):
        self.client.force_login(self.user_a)

    def test_follow_creates_notification(self):
        self.client.post(
            reverse(
                'follows:toggle_follow',
                args=[self.user_b.username]
            )
        )

        self.assertTrue(
            Notification.objects.filter(
                recipient=self.user_b,
                actor=self.user_a,
                notification_type='follow'
            ).exists()
        )

    def test_unfollow_deletes_follow_notification(self):
        Follow.objects.create(
            follower=self.user_a,
            following=self.user_b
        )

        Notification.objects.create(
            recipient=self.user_b,
            actor=self.user_a,
            notification_type='follow'
        )

        self.client.post(
            reverse(
                'follows:toggle_follow',
                args=[self.user_b.username]
            )
        )

        self.assertFalse(
            Notification.objects.filter(
                recipient=self.user_b,
                actor=self.user_a,
                notification_type='follow'
            ).exists()
        )
