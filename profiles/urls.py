
from django.urls import path
from . import views

app_name = 'profiles'

urlpatterns = [

    # Current user's profile
    path(
        '',
        views.profile_detail,
        name='profile'
    ),

    # Edit profile
    path(
        'edit/',
        views.edit_profile,
        name='edit_profile'
    ),

    # Public profile
    path(
        'user/<str:username>/',
        views.public_profile,
        name='public_profile'
    ),

]
