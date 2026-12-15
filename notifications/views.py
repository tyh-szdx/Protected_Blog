
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST, require_GET

from .models import Notification


@login_required
def notification_list(request):
    """Display notifications belonging to the current user."""

    notifications = Notification.objects.filter(
        recipient=request.user
    ).select_related(
        'actor',
        'post',
        'comment',
    )

    unread_count = notifications.filter(
        is_read=False
    ).count()

    paginator = Paginator(notifications, 15)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'notifications': page_obj,
        'page_obj': page_obj,
        'unread_count': unread_count,
        'total_count': notifications.count(),
    }

    return render(
        request,
        'notifications/notification_list.html',
        context
    )


@login_required
@require_GET
def unread_count(request):
    """Return the current user's unread notification count."""

    count = Notification.objects.filter(
        recipient=request.user,
        is_read=False
    ).count()

    return JsonResponse({
        'unread_count': count,
    })


@login_required
@require_POST
def mark_notification_read(request, notification_id):
    """Mark one notification as read and open its related content."""

    notification = get_object_or_404(
        Notification,
        id=notification_id,
        recipient=request.user
    )

    notification.is_read = True
    notification.save(update_fields=['is_read'])

    if notification.post_id:
        target_url = redirect(
            'blogs:post_detail',
            post_id=notification.post_id
        ).url

        if notification.comment_id:
            target_url += f'#comment-{notification.comment_id}'

        return redirect(target_url)

    return redirect('notifications:list')


@login_required
@require_POST
def mark_all_read(request):
    """Mark all notifications of the current user as read."""

    Notification.objects.filter(
        recipient=request.user,
        is_read=False
    ).update(is_read=True)

    return redirect('notifications:list')


@login_required
@require_POST
def delete_notification(request, notification_id):
    """Delete one notification belonging to the current user."""

    notification = get_object_or_404(
        Notification,
        id=notification_id,
        recipient=request.user
    )

    notification.delete()

    return redirect('notifications:list')
