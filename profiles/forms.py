from django import forms
from .models import Profile


class ProfileForm(forms.ModelForm):

    class Meta:
        model = Profile

        fields = [
            'avatar',
            'bio',
            'location',
            'website',
        ]

        labels = {
            'avatar': 'Profile Avatar',
            'bio': 'Biography',
            'location': 'Location',
            'website': 'Personal Website',
        }

        widgets = {
            'bio': forms.Textarea(attrs={
                'rows': 5,
                'placeholder': 'Tell us about yourself...',
            }),

            'location': forms.TextInput(attrs={
                'placeholder': 'Your city or country',
            }),

            'website': forms.URLInput(attrs={
                'placeholder': 'https://example.com',
            }),
        }

    def clean_avatar(self):
        avatar = self.cleaned_data.get('avatar')

        if avatar and avatar.size > 5 * 1024 * 1024:
            raise forms.ValidationError(
                'Avatar size must not exceed 5 MB.'
            )

        return avatar