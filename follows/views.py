
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.utils.http import url_has_allowed_host_and_scheme

from .models import Follow

from notifications.models import Notification
from notifications.services import (
    create_notification,
    delete_notification,
)


User = get_user_model()


@login_required
@require_POST
def toggle_follow(request, username):
    """Follow or unfollow another user."""

    target_user = get_object_or_404(
        User,
        username=username
    )

    if request.user == target_user:
        return redirect('blogs:index')

    follow, created = Follow.objects.get_or_create(
        follower=request.user,
        following=target_user
    )

    if created:
        # Create notification for the followed user.
        create_notification(
            recipient=target_user,
            actor=request.user,
            notification_type=Notification.NotificationType.FOLLOW,
        )

    else:
        # Remove notification when unfollowing.
        follow.delete()

        delete_notification(
            recipient=target_user,
            actor=request.user,
            notification_type=Notification.NotificationType.FOLLOW,
        )

    next_url = request.POST.get('next', '')

    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure()
    ):
        return redirect(next_url)

    return redirect('blogs:index')


@login_required
def following_list(request, username):
    """Display users followed by a specific user."""

    profile_user = get_object_or_404(
        User,
        username=username
    )

    follows = Follow.objects.filter(
        follower=profile_user
    ).select_related('following')

    people = [
        item.following for item in follows
    ]

    following_user_ids = set(
        Follow.objects.filter(
            follower=request.user,
            following__in=people
        ).values_list('following_id', flat=True)
    )

    context = {
        'list_title': f'{username} is Following',
        'list_username': username,
        'people': people,
        'following_user_ids': following_user_ids,
    }

    return render(
        request,
        'follows/user_list.html',
        context
    )


@login_required
def followers_list(request, username):
    """Display followers of a specific user."""

    profile_user = get_object_or_404(
        User,
        username=username
    )

    follows = Follow.objects.filter(
        following=profile_user
    ).select_related('follower')

    people = [
        item.follower for item in follows
    ]

    following_user_ids = set(
        Follow.objects.filter(
            follower=request.user,
            following__in=people
        ).values_list('following_id', flat=True)
    )

    context = {
        'list_title': f'{username} Followers',
        'list_username': username,
        'people': people,
        'following_user_ids': following_user_ids,
    }

    return render(
        request,
        'follows/user_list.html',
        context
    )
