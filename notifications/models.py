from django.db import models

# Create your models here.

from django.db import models
from django.conf import settings


class Notification(models.Model):
    """A notification received by a user."""

    class NotificationType(models.TextChoices):
        FOLLOW = 'follow', 'New follower'
        POST_LIKE = 'post_like', 'Post liked'
        COMMENT = 'comment', 'New comment'
        REPLY = 'reply', 'New reply'
        COMMENT_LIKE = 'comment_like', 'Comment liked'

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name='Recipient'
    )

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sent_notifications',
        verbose_name='Actor'
    )

    notification_type = models.CharField(
        max_length=30,
        choices=NotificationType.choices
    )

    post = models.ForeignKey(
        'blogs.BlogPost',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications'
    )

    comment = models.ForeignKey(
        'blogs.Comment',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications'
    )

    is_read = models.BooleanField(
        default=False,
        db_index=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ['-created_at', '-id']
        indexes = [
            models.Index(
                fields=['recipient', 'is_read', '-created_at'],
                name='notification_user_read_idx'
            ),
        ]
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'

    def __str__(self):
        actor_name = (
            self.actor.username
            if self.actor else 'Deleted user'
        )
        return (
            f'{actor_name} - {self.get_notification_type_display()} '
            f'- {self.recipient.username}'
        )
