from django.db import models

# Create your models here.

from django.conf import settings
from django.db import models
from django.db.models import Q, F


class Follow(models.Model):
    """A relationship between two users."""

    follower = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='following_relations',
        verbose_name='关注者'
    )

    following = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='follower_relations',
        verbose_name='被关注者'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='关注时间'
    )

    class Meta:
        verbose_name = '用户关注'
        verbose_name_plural = '用户关注'

        ordering = ['-created_at']

        constraints = [
            models.UniqueConstraint(
                fields=['follower', 'following'],
                name='unique_user_follow'
            ),
            models.CheckConstraint(
                condition=~Q(follower=F('following')),
                name='prevent_self_follow'
            ),
        ]

    def __str__(self):
        return (
            f'{self.follower.username} follows '
            f'{self.following.username}'
        )
