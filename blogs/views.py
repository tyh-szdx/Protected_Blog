
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import Paginator
from django.views.decorators.http import require_POST

from .models import BlogPost, Comment, PostLike, CommentLike
from .forms import BlogPostForm, CommentForm

from notifications.models import Notification
from notifications.services import (
    create_notification,
    delete_notification,
)


def index(request):
    """Display all public blog posts with search and pagination."""

    query = request.GET.get('q', '').strip()

    posts = BlogPost.objects.select_related(
        'owner'
    ).order_by('-date_added')

    if query:
        posts = posts.filter(title__icontains=query)

    paginator = Paginator(posts, 5)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'posts': page_obj,
        'page_obj': page_obj,
        'query': query,
    }

    return render(request, 'blogs/index.html', context)


def _get_post_detail_context(request, post, comment_form=None):
    """Build context for the blog post detail page."""

    if comment_form is None:
        comment_form = CommentForm()

    comments = post.comments.filter(
        parent__isnull=True
    ).select_related(
        'author'
    ).prefetch_related(
        'replies__author',
        'likes',
        'replies__likes'
    )

    liked_comment_ids = set()

    if request.user.is_authenticated:
        liked_comment_ids = set(
            CommentLike.objects.filter(
                user=request.user,
                comment__post=post
            ).values_list(
                'comment_id',
                flat=True
            )
        )

    return {
        'post': post,
        'comments': comments,
        'comment_form': comment_form,
        'likes_count': post.likes.count(),
        'user_has_liked': (
            request.user.is_authenticated
            and post.likes.filter(user=request.user).exists()
        ),
        'liked_comment_ids': liked_comment_ids,
    }


def post_detail(request, post_id):
    """Display a single public blog post."""

    post = get_object_or_404(
        BlogPost.objects.select_related('owner'),
        id=post_id
    )

    context = _get_post_detail_context(request, post)

    return render(
        request,
        'blogs/detail.html',
        context
    )


@login_required
def new_post(request):
    """Create a new blog post."""

    if request.method == 'POST':
        form = BlogPostForm(request.POST)

        if form.is_valid():
            post = form.save(commit=False)
            post.owner = request.user
            post.save()

            return redirect('blogs:index')

    else:
        form = BlogPostForm()

    return render(request, 'blogs/new_post.html', {
        'form': form,
    })


@login_required
def edit_post(request, post_id):
    """Edit only the current user's blog post."""

    post = get_object_or_404(
        BlogPost,
        id=post_id,
        owner=request.user
    )

    if request.method == 'POST':
        form = BlogPostForm(
            request.POST,
            instance=post
        )

        if form.is_valid():
            form.save()

            return redirect(
                'blogs:post_detail',
                post_id=post.id
            )

    else:
        form = BlogPostForm(instance=post)

    return render(request, 'blogs/edit_post.html', {
        'form': form,
        'post': post,
    })


@login_required
def delete_post(request, post_id):
    """Delete only the current user's blog post."""

    post = get_object_or_404(
        BlogPost,
        id=post_id,
        owner=request.user
    )

    if request.method == 'POST':
        post.delete()
        return redirect('blogs:my_posts')

    return render(request, 'blogs/delete_post.html', {
        'post': post,
    })


@login_required
def my_posts(request):
    """Display the current user's own blog posts."""

    query = request.GET.get('q', '').strip()

    posts = BlogPost.objects.filter(
        owner=request.user
    ).order_by('-date_added')

    total_posts = posts.count()

    if query:
        posts = posts.filter(title__icontains=query)

    paginator = Paginator(posts, 5)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'posts': page_obj,
        'page_obj': page_obj,
        'query': query,
        'total_posts': total_posts,
    }

    return render(request, 'blogs/my_posts.html', context)


def register(request):
    """Register a new user."""

    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            return redirect('blogs:index')

    else:
        form = UserCreationForm()

    return render(request, 'registration/register.html', {
        'form': form,
    })


@login_required
@require_POST
def toggle_like(request, post_id):
    """Like or unlike a blog post and notify its owner."""

    post = get_object_or_404(
        BlogPost,
        id=post_id
    )

    like, created = PostLike.objects.get_or_create(
        post=post,
        user=request.user,
    )

    if created:
        if post.owner:
            create_notification(
                recipient=post.owner,
                actor=request.user,
                notification_type=Notification.NotificationType.POST_LIKE,
                post=post,
            )

    else:
        like.delete()

        if post.owner:
            delete_notification(
                recipient=post.owner,
                actor=request.user,
                notification_type=Notification.NotificationType.POST_LIKE,
                post=post,
            )

    return redirect(
        'blogs:post_detail',
        post_id=post.id
    )


@login_required
@require_POST
def toggle_comment_like(request, comment_id):
    """Like or unlike a comment or reply."""

    comment = get_object_or_404(
        Comment.objects.select_related('post', 'author'),
        id=comment_id
    )

    like, created = CommentLike.objects.get_or_create(
        comment=comment,
        user=request.user
    )

    if created:
        create_notification(
            recipient=comment.author,
            actor=request.user,
            notification_type=Notification.NotificationType.COMMENT_LIKE,
            post=comment.post,
            comment=comment,
        )

    else:
        like.delete()

        delete_notification(
            recipient=comment.author,
            actor=request.user,
            notification_type=Notification.NotificationType.COMMENT_LIKE,
            post=comment.post,
            comment=comment,
        )

    return redirect(
        'blogs:post_detail',
        post_id=comment.post_id
    )


@login_required
@require_POST
def add_comment(request, post_id):
    """Add a top-level comment and notify the post owner."""

    post = get_object_or_404(
        BlogPost,
        id=post_id
    )

    form = CommentForm(request.POST)

    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.parent = None
        comment.save()

        if post.owner:
            create_notification(
                recipient=post.owner,
                actor=request.user,
                notification_type=Notification.NotificationType.COMMENT,
                post=post,
                comment=comment,
            )

        return redirect(
            'blogs:post_detail',
            post_id=post.id
        )

    context = _get_post_detail_context(
        request,
        post,
        comment_form=form
    )

    return render(
        request,
        'blogs/detail.html',
        context,
        status=400
    )


@login_required
@require_POST
def add_reply(request, post_id, comment_id):
    """Reply to an existing top-level comment."""

    post = get_object_or_404(
        BlogPost,
        id=post_id
    )

    parent_comment = get_object_or_404(
        Comment,
        id=comment_id,
        post=post,
        parent__isnull=True
    )

    form = CommentForm(request.POST)

    if form.is_valid():
        reply = form.save(commit=False)
        reply.post = post
        reply.author = request.user
        reply.parent = parent_comment
        reply.save()

        create_notification(
            recipient=parent_comment.author,
            actor=request.user,
            notification_type=Notification.NotificationType.REPLY,
            post=post,
            comment=reply,
        )

        return redirect(
            'blogs:post_detail',
            post_id=post.id
        )

    context = _get_post_detail_context(
        request,
        post
    )

    context['reply_error'] = (
        'Reply cannot be empty. Please try again.'
    )

    return render(
        request,
        'blogs/detail.html',
        context,
        status=400
    )


@login_required
@require_POST
def delete_comment(request, comment_id):
    """Delete only the current user's own comment or reply."""

    comment = get_object_or_404(
        Comment,
        id=comment_id,
        author=request.user
    )

    post_id = comment.post_id

    comment.delete()

    return redirect(
        'blogs:post_detail',
        post_id=post_id
    )
