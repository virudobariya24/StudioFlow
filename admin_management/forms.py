from django import forms

from accounts.forms import ACCENT_CHOICES, DENSITY_CHOICES, THEME_CHOICES

ANIMATION_CHOICES = [
    ('on', 'Smooth Animations Enabled'),
    ('off', 'Reduced / No Animations'),
]


class AdminLoginForm(forms.Form):
    """Custom login form for the StudioFlow Admin Panel."""

    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Admin username'}),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'}),
    )


class AdminPanelCustomizeForm(forms.Form):
    """Form for customizing the StudioFlow Admin Panel and workspace UI."""

    theme = forms.ChoiceField(
        choices=THEME_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control', 'id': 'id_admin_theme'}),
    )
    accent = forms.ChoiceField(
        choices=ACCENT_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control', 'id': 'id_admin_accent'}),
    )
    density = forms.ChoiceField(
        choices=DENSITY_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control', 'id': 'id_admin_density'}),
    )
    animations = forms.ChoiceField(
        choices=ANIMATION_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control', 'id': 'id_admin_animations'}),
    )
