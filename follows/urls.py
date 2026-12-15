
from django.urls import path

from . import views


app_name = 'follows'


urlpatterns = [
    path(
        '<str:username>/toggle/',
        views.toggle_follow,
        name='toggle_follow'
    ),

    path(
        '<str:username>/following/',
        views.following_list,
        name='following_list'
    ),

    path(
        '<str:username>/followers/',
        views.followers_list,
        name='followers_list'
    ),
]
