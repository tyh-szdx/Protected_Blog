from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'location',
        'updated_at',
    )

    search_fields = (
        'user__username',
        'bio',
        'location',
    )

    readonly_fields = (
        'updated_at',
    )