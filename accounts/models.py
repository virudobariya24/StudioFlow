from django.conf import settings
from django.db import models


class UserProfile(models.Model):
    """Stores additional profile fields such as mobile number for StudioFlow users."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile',
    )
    mobile = models.CharField(max_length=15)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user.get_full_name() or self.user.username} ({self.mobile})'
