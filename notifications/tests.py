
import json

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from notifications.models import Notification
from blogs.models import BlogPost, Comment


User = get_user_model()


class NotificationTestBase(TestCase):
    """Shared test data."""

    @classmethod
    def setUpTestData(cls):
        cls.user_a = User.objects.create_user(
            username='notifyuser_a',
            password='TestPassword123!'
        )

        cls.user_b = User.objects.create_user(
            username='notifyuser_b',
            password='TestPassword123!'
        )

        cls.post = BlogPost.objects.create(
            title='Notification Test Post',
            text='Notification test content.',
            owner=cls.user_a
        )

        cls.comment = Comment.objects.create(
            post=cls.post,
            author=cls.user_a,
            content='Notification test comment'
        )

        cls.notification = Notification.objects.create(
            recipient=cls.user_a,
            actor=cls.user_b,
            notification_type='follow'
        )


class NotificationPageTests(NotificationTestBase):
    """Test notification center."""

    def test_notification_list_requires_login(self):
        response = self.client.get(
            reverse('notifications:list')
        )

        self.assertEqual(response.status_code, 302)

    def test_notification_list_loads(self):
        self.client.force_login(self.user_a)

        response = self.client.get(
            reverse('notifications:list')
        )

        self.assertEqual(response.status_code, 200)

    def test_notification_list_contains_notification(self):
        self.client.force_login(self.user_a)

        response = self.client.get(
            reverse('notifications:list')
        )

        self.assertContains(response, 'notifyuser_b')

    def test_notification_list_only_shows_own_notifications(self):
        Notification.objects.create(
            recipient=self.user_b,
            actor=self.user_a,
            notification_type='follow'
        )

        self.client.force_login(self.user_a)

        response = self.client.get(
            reverse('notifications:list')
        )

        notifications = list(
            response.context['notifications']
        )

        self.assertTrue(
            all(
                item.recipient_id == self.user_a.id
                for item in notifications
            )
        )

    def test_unread_count(self):
        self.client.force_login(self.user_a)

        response = self.client.get(
            '/notifications/unread-count/'
        )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertEqual(data['unread_count'], 1)


class NotificationReadTests(NotificationTestBase):
    """Test notification read operations."""

    def setUp(self):
        self.client.force_login(self.user_a)

    def test_mark_single_notification_read(self):
        response = self.client.post(
            reverse(
                'notifications:mark_read',
                args=[self.notification.id]
            )
        )

        self.assertEqual(response.status_code, 302)

        self.notification.refresh_from_db()

        self.assertTrue(self.notification.is_read)

    def test_mark_all_notifications_read(self):
        Notification.objects.create(
            recipient=self.user_a,
            actor=self.user_b,
            notification_type='post_like'
        )

        response = self.client.post(
            reverse('notifications:mark_all_read')
        )

        self.assertEqual(response.status_code, 302)

        unread_count = Notification.objects.filter(
            recipient=self.user_a,
            is_read=False
        ).count()

        self.assertEqual(unread_count, 0)

    def test_read_notification_redirects_to_post(self):
        notification = Notification.objects.create(
            recipient=self.user_a,
            actor=self.user_b,
            notification_type='comment',
            post=self.post,
            comment=self.comment
        )

        response = self.client.post(
            reverse(
                'notifications:mark_read',
                args=[notification.id]
            )
        )

        self.assertEqual(response.status_code, 302)

        self.assertIn(
            reverse(
                'blogs:post_detail',
                args=[self.post.id]
            ),
            response.url
        )

        self.assertIn(
            f'#comment-{self.comment.id}',
            response.url
        )


class NotificationDeleteTests(NotificationTestBase):
    """Test notification deletion and permissions."""

    def setUp(self):
        self.client.force_login(self.user_a)

    def test_delete_notification(self):
        response = self.client.post(
            reverse(
                'notifications:delete',
                args=[self.notification.id]
            )
        )

        self.assertEqual(response.status_code, 302)

        self.assertFalse(
            Notification.objects.filter(
                id=self.notification.id
            ).exists()
        )

    def test_other_user_cannot_delete_notification(self):
        self.client.force_login(self.user_b)

        response = self.client.post(
            reverse(
                'notifications:delete',
                args=[self.notification.id]
            )
        )

        self.assertEqual(response.status_code, 404)

        self.assertTrue(
            Notification.objects.filter(
                id=self.notification.id
            ).exists()
        )

    def test_other_user_cannot_read_notification(self):
        self.client.force_login(self.user_b)

        response = self.client.post(
            reverse(
                'notifications:mark_read',
                args=[self.notification.id]
            )
        )

        self.assertEqual(response.status_code, 404)

        self.notification.refresh_from_db()

        self.assertFalse(self.notification.is_read)

    def test_get_request_cannot_delete_notification(self):
        response = self.client.get(
            reverse(
                'notifications:delete',
                args=[self.notification.id]
            )
        )

        self.assertEqual(response.status_code, 405)

    def test_get_request_cannot_mark_all_read(self):
        response = self.client.get(
            reverse('notifications:mark_all_read')
        )

        self.assertEqual(response.status_code, 405)
