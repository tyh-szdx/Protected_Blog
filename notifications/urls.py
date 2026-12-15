
from django.urls import path

from . import views


app_name = 'notifications'


urlpatterns = [
    path(
        '',
        views.notification_list,
        name='list'
    ),

    path(
        'unread-count/',
        views.unread_count,
        name='unread_count'
    ),

    path(
        'read-all/',
        views.mark_all_read,
        name='mark_all_read'
    ),

    path(
        '<int:notification_id>/read/',
        views.mark_notification_read,
        name='mark_read'
    ),

    path(
        '<int:notification_id>/delete/',
        views.delete_notification,
        name='delete'
    ),
]
