from django import template

register = template.Library()


@register.simple_tag(takes_context=True)
def unread_notification_count(context):
    """Return the current user's unread notification count."""

    user = context.get('user')

    if not user or not user.is_authenticated:
        return 0

    return user.notifications.filter(
        is_read=False
    ).count()