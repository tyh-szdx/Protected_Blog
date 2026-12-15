
from django.urls import path
from . import views

app_name = 'blogs'

urlpatterns = [

    path(
        '',
        views.index,
        name='index'
    ),

    path(
        'posts/<int:post_id>/',
        views.post_detail,
        name='post_detail'
    ),

    path(
        'posts/new/',
        views.new_post,
        name='new_post'
    ),

    path(
        'posts/<int:post_id>/edit/',
        views.edit_post,
        name='edit_post'
    ),

    path(
        'posts/<int:post_id>/delete/',
        views.delete_post,
        name='delete_post'
    ),

    path(
        'my-posts/',
        views.my_posts,
        name='my_posts'
    ),

    path(
        'posts/<int:post_id>/like/',
        views.toggle_like,
        name='toggle_like'
    ),

    path(
        'posts/<int:post_id>/comments/add/',
        views.add_comment,
        name='add_comment'
    ),

    path(
        'posts/<int:post_id>/comments/<int:comment_id>/reply/',
        views.add_reply,
        name='add_reply'
    ),

    path(
        'comments/<int:comment_id>/delete/',
        views.delete_comment,
        name='delete_comment'
    ),

    path(
        'comments/<int:comment_id>/like/',
        views.toggle_comment_like,
        name='toggle_comment_like'
    ),

]
