
from django import forms
from .models import BlogPost, Comment


class BlogPostForm(forms.ModelForm):
    """Form for creating and editing blog posts."""

    class Meta:
        model = BlogPost
        fields = ['title', 'text']
        labels = {
            'title': 'Post Title',
            'text': 'Post Content',
        }
        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'Enter your blog post title',
            }),
            'text': forms.Textarea(attrs={
                'rows': 10,
                'placeholder': 'Write your blog post here...',
            }),
        }


class CommentForm(forms.ModelForm):
    """Form for creating comments and replies."""

    class Meta:
        model = Comment
        fields = ['content']
        labels = {
            'content': 'Your Comment',
        }
        widgets = {
            'content': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Write your comment here...',
                'maxlength': 2000,
            }),
        }

    def clean_content(self):
        content = self.cleaned_data['content'].strip()

        if not content:
            raise forms.ValidationError(
                'Comment cannot be empty.'
            )

        return content
