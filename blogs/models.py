
from django.db import models
from django.conf import settings


class BlogPost(models.Model):
    """A blog post."""

    title = models.CharField(max_length=200)
    text = models.TextField()
    date_added = models.DateTimeField(auto_now_add=True)

    # Every blog post must belong to a specific user.
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='blog_posts',
    )

    def __str__(self):
        return self.title


class Comment(models.Model):
    """A comment or reply written by a user."""

    post = models.ForeignKey(
        BlogPost,
        on_delete=models.CASCADE,
        related_name='comments',
    )

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='blog_comments',
    )

    content = models.TextField(max_length=2000)

    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        related_name='replies',
        null=True,
        blank=True,
    )

    date_added = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['date_added', 'id']

    def __str__(self):
        return f'Comment by {self.author} on {self.post}'

    @property
    def is_reply(self):
        return self.parent_id is not None


class PostLike(models.Model):
    """A like given by a user to a blog post."""

    post = models.ForeignKey(
        BlogPost,
        on_delete=models.CASCADE,
        related_name='likes',
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='blog_post_likes',
    )

    date_added = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_added']

        constraints = [
            models.UniqueConstraint(
                fields=['post', 'user'],
                name='unique_post_like',
            ),
        ]

    def __str__(self):
        return f'{self.user.username} likes {self.post.title}'


class CommentLike(models.Model):
    """A like given by a user to a comment or reply."""

    comment = models.ForeignKey(
        Comment,
        on_delete=models.CASCADE,
        related_name='likes',
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='comment_likes',
    )

    date_added = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_added']

        constraints = [
            models.UniqueConstraint(
                fields=['comment', 'user'],
                name='unique_comment_like',
            ),
        ]

    def __str__(self):
        return f'{self.user.username} likes comment {self.comment_id}'
