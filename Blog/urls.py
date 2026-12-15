
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static

from blogs import views


urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),

    # Blog application
    path('', include('blogs.urls')),

    # User profile application
    path('profile/', include('profiles.urls')),

    # Follow application
    path('follows/', include('follows.urls')),

    # Notification application
    path('notifications/', include('notifications.urls')),

    # Login
    path(
        'accounts/login/',
        auth_views.LoginView.as_view(
            template_name='registration/login.html'
        ),
        name='login'
    ),

    # Logout
    path(
        'accounts/logout/',
        auth_views.LogoutView.as_view(
            next_page='blogs:index'
        ),
        name='logout'
    ),

    # Registration
    path(
        'accounts/register/',
        views.register,
        name='register'
    ),
]


# Media files
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
