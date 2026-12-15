
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from blogs.models import BlogPost
from follows.models import Follow

from .models import Profile
from .forms import ProfileForm


User = get_user_model()


@login_required
def profile_detail(request):
    """Display the current user's profile."""

    profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    posts = BlogPost.objects.filter(
        owner=request.user
    ).order_by('-date_added', '-id')

    context = {
        'profile': profile,
        'total_posts': posts.count(),
        'recent_posts': posts[:5],
        'following_count': Follow.objects.filter(
            follower=request.user
        ).count(),
        'followers_count': Follow.objects.filter(
            following=request.user
        ).count(),
    }

    return render(
        request,
        'profiles/profile.html',
        context
    )


@login_required
def edit_profile(request):
    """Allow users to edit their own profile."""

    profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':
        form = ProfileForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Your profile has been updated successfully.'
            )

            return redirect('profiles:profile')

    else:
        form = ProfileForm(instance=profile)

    return render(
        request,
        'profiles/edit_profile.html',
        {
            'form': form,
            'profile': profile,
        }
    )


def public_profile(request, username):
    """Display another user's public profile."""

    profile_user = get_object_or_404(
        User,
        username=username
    )

    profile = Profile.objects.filter(
        user=profile_user
    ).first()

    posts = BlogPost.objects.filter(
        owner=profile_user
    ).order_by('-date_added', '-id')

    following_count = Follow.objects.filter(
        follower=profile_user
    ).count()

    followers_count = Follow.objects.filter(
        following=profile_user
    ).count()

    is_following = False

    if request.user.is_authenticated:
        is_following = Follow.objects.filter(
            follower=request.user,
            following=profile_user
        ).exists()

    context = {
        'profile_user': profile_user,
        'profile': profile,
        'posts': posts,
        'total_posts': posts.count(),
        'following_count': following_count,
        'followers_count': followers_count,
        'is_following': is_following,
    }

    return render(
        request,
        'profiles/public_profile.html',
        context
    )
