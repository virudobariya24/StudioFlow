import re

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

THEME_CHOICES = [
    ('warm', 'Warm Studio (Light)'),
    ('slate', 'Soft Slate'),
    ('midnight', 'Midnight Studio (Dark)'),
]

ACCENT_CHOICES = [
    ('amber', 'Amber Gold'),
    ('indigo', 'Royal Indigo'),
    ('emerald', 'Emerald Green'),
    ('coral', 'Studio Coral'),
]

DENSITY_CHOICES = [
    ('comfortable', 'Comfortable'),
    ('compact', 'Compact'),
]


class PanelCustomizeForm(forms.Form):
    """Form for customizing the StudioFlow User Panel appearance."""

    theme = forms.ChoiceField(
        choices=THEME_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control', 'id': 'id_panel_theme'}),
    )
    accent = forms.ChoiceField(
        choices=ACCENT_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control', 'id': 'id_panel_accent'}),
    )
    density = forms.ChoiceField(
        choices=DENSITY_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control', 'id': 'id_panel_density'}),
    )
    show_tips = forms.BooleanField(
        required=False,
        label='Show Studio Tips Widget',
    )


class UserLoginForm(forms.Form):
    """Login form accepting email or username and password."""

    identifier = forms.CharField(
        label='Email or Username',
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'you@example.com or username'}),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Enter your password'}),
    )


class UserRegistrationForm(forms.Form):
    """Registration form with name, email, mobile, and password."""

    name = forms.CharField(
        label='Full Name',
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your full name'}),
    )
    email = forms.EmailField(
        label='Email Address',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'you@example.com'}),
    )
    mobile = forms.CharField(
        label='Mobile Number',
        max_length=15,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 9876543210'}),
    )
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Create a strong password'}),
    )
    confirm_password = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Re-enter your password'}),
    )

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        User = get_user_model()
        if User.objects.filter(email__iexact=email).exists() or User.objects.filter(username__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def clean_mobile(self):
        mobile = re.sub(r'\s+', '', self.cleaned_data['mobile'])
        if not re.fullmatch(r'(\+?\d{10,14})', mobile):
            raise forms.ValidationError('Enter a valid 10 to 14 digit mobile number.')
        return mobile

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', 'Passwords do not match.')
        elif password:
            validate_password(password)
        return cleaned_data


class ForgotPasswordForm(forms.Form):
    """Request an OTP to reset password via email."""

    email = forms.EmailField(
        label='Registered Email',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter your registered email'}),
    )

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        User = get_user_model()
        if not User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('No account found with this email address.')
        return email


class VerifyOTPForm(forms.Form):
    """Verify the 6-digit OTP sent for password reset."""

    otp = forms.CharField(
        label='6-Digit OTP',
        max_length=6,
        min_length=6,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter 6-digit OTP', 'inputmode': 'numeric'}),
    )

    def clean_otp(self):
        otp = self.cleaned_data['otp'].strip()
        if not otp.isdigit():
            raise forms.ValidationError('OTP must be a 6-digit number.')
        return otp


class ResetPasswordForm(forms.Form):
    """Set a new password after OTP verification."""

    new_password = forms.CharField(
        label='New Password',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Enter new password'}),
    )
    confirm_password = forms.CharField(
        label='Confirm New Password',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirm new password'}),
    )

    def clean(self):
        cleaned_data = super().clean()
        new_password = cleaned_data.get('new_password')
        confirm_password = cleaned_data.get('confirm_password')
        if new_password and confirm_password and new_password != confirm_password:
            self.add_error('confirm_password', 'Passwords do not match.')
        elif new_password:
            validate_password(new_password)
        return cleaned_data


class UserProfileForm(forms.Form):
    """Form for editing the logged-in user's name, email, and mobile number."""

    name = forms.CharField(
        label='Full Name',
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your full name'}),
    )
    email = forms.EmailField(
        label='Email Address',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'you@example.com'}),
    )
    mobile = forms.CharField(
        label='Mobile Number',
        max_length=15,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 9876543210'}),
    )

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        User = get_user_model()
        qs = User.objects.filter(email__iexact=email)
        if self.user is not None:
            qs = qs.exclude(pk=self.user.pk)
        if qs.exists():
            raise forms.ValidationError('Another account already uses this email address.')
        return email

    def clean_mobile(self):
        mobile = re.sub(r'\s+', '', self.cleaned_data['mobile'])
        if not re.fullmatch(r'(\+?\d{10,14})', mobile):
            raise forms.ValidationError('Enter a valid 10 to 14 digit mobile number.')
        return mobile
