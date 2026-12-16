
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from blogs.models import BlogPost, Comment, PostLike, CommentLike

User = get_user_model()


class BlogTestBase(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username='bloguser',
            password='TestPassword123!'
        )

        cls.other_user = User.objects.create_user(
            username='otheruser',
            password='TestPassword123!'
        )

        cls.post = BlogPost.objects.create(
            title='Test Blog Post',
            text='This is a test blog post.',
            owner=cls.user
        )

        cls.comment = Comment.objects.create(
            post=cls.post,
            author=cls.user,
            content='Test comment'
        )


class BlogPageTests(BlogTestBase):

    def test_homepage(self):
        response = self.client.get(reverse('blogs:index'))
        self.assertEqual(response.status_code, 200)

    def test_post_detail(self):
        response = self.client.get(
            reverse('blogs:post_detail', args=[self.post.id])
        )
        self.assertEqual(response.status_code, 200)

    def test_post_detail_contains_content(self):
        response = self.client.get(
            reverse('blogs:post_detail', args=[self.post.id])
        )
        self.assertContains(response, 'Test Blog Post')

    def test_my_posts_requires_login(self):
        response = self.client.get(reverse('blogs:my_posts'))
        self.assertEqual(response.status_code, 302)


class BlogPostTests(BlogTestBase):

    def test_create_post(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('blogs:new_post'),
            {
                'title': 'New Test Post',
                'text': 'New test content.'
            }
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            BlogPost.objects.filter(
                title='New Test Post',
                owner=self.user
            ).exists()
        )

    def test_edit_own_post(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('blogs:edit_post', args=[self.post.id]),
            {
                'title': 'Updated Test Post',
                'text': 'Updated content.'
            }
        )

        self.assertEqual(response.status_code, 302)

        self.post.refresh_from_db()
        self.assertEqual(self.post.title, 'Updated Test Post')

    def test_other_user_cannot_edit_post(self):
        self.client.force_login(self.other_user)

        response = self.client.get(
            reverse('blogs:edit_post', args=[self.post.id])
        )

        self.assertEqual(response.status_code, 404)
    def test_other_user_cannot_edit_post_via_post(self):
        self.client.force_login(self.other_user)

        original_title = self.post.title
        original_text = self.post.text

        response = self.client.post(
            reverse('blogs:edit_post', args=[self.post.id]),
            {
                'title': 'Unauthorized Modified Title',
                'text': 'Unauthorized Modified Content.'
            }
        )

        self.assertEqual(response.status_code, 404)

        self.post.refresh_from_db()

        self.assertEqual(self.post.title, original_title)
        self.assertEqual(self.post.text, original_text)

    def test_other_user_cannot_delete_post(self):
        self.client.force_login(self.other_user)

        response = self.client.post(
            reverse('blogs:delete_post', args=[self.post.id])
        )

        self.assertEqual(response.status_code, 404)
        self.assertTrue(
            BlogPost.objects.filter(id=self.post.id).exists()
        )


class PostLikeTests(BlogTestBase):

    def test_like_post(self):
        self.client.force_login(self.other_user)

        response = self.client.post(
            reverse('blogs:toggle_like', args=[self.post.id])
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            PostLike.objects.filter(
                post=self.post,
                user=self.other_user
            ).exists()
        )

    def test_unlike_post(self):
        PostLike.objects.create(
            post=self.post,
            user=self.other_user
        )

        self.client.force_login(self.other_user)

        self.client.post(
            reverse('blogs:toggle_like', args=[self.post.id])
        )

        self.assertFalse(
            PostLike.objects.filter(
                post=self.post,
                user=self.other_user
            ).exists()
        )


class CommentTests(BlogTestBase):

    def test_add_comment(self):
        self.client.force_login(self.other_user)

        response = self.client.post(
            reverse('blogs:add_comment', args=[self.post.id]),
            {'content': 'New test comment'}
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Comment.objects.filter(
                post=self.post,
                author=self.other_user,
                content='New test comment'
            ).exists()
        )

    def test_add_reply(self):
        self.client.force_login(self.other_user)

        response = self.client.post(
            reverse(
                'blogs:add_reply',
                args=[self.post.id, self.comment.id]
            ),
            {'content': 'Test reply'}
        )

        self.assertEqual(response.status_code, 302)

        self.assertTrue(
            Comment.objects.filter(
                post=self.post,
                author=self.other_user,
                parent=self.comment,
                content='Test reply'
            ).exists()
        )

    def test_other_user_cannot_delete_comment(self):
        self.client.force_login(self.other_user)

        response = self.client.post(
            reverse(
                'blogs:delete_comment',
                args=[self.comment.id]
            )
        )

        self.assertEqual(response.status_code, 404)
        self.assertTrue(
            Comment.objects.filter(id=self.comment.id).exists()
        )

    def test_author_can_delete_comment(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse(
                'blogs:delete_comment',
                args=[self.comment.id]
            )
        )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            Comment.objects.filter(id=self.comment.id).exists()
        )


class CommentLikeTests(BlogTestBase):

    def test_like_comment(self):
        self.client.force_login(self.other_user)

        response = self.client.post(
            reverse(
                'blogs:toggle_comment_like',
                args=[self.comment.id]
            )
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            CommentLike.objects.filter(
                comment=self.comment,
                user=self.other_user
            ).exists()
        )

    def test_unlike_comment(self):
        CommentLike.objects.create(
            comment=self.comment,
            user=self.other_user
        )

        self.client.force_login(self.other_user)

        self.client.post(
            reverse(
                'blogs:toggle_comment_like',
                args=[self.comment.id]
            )
        )

        self.assertFalse(
            CommentLike.objects.filter(
                comment=self.comment,
                user=self.other_user
            ).exists()
        )
