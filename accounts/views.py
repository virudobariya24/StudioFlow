import secrets
import time

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.shortcuts import redirect, render

from .forms import (
    ForgotPasswordForm,
    PanelCustomizeForm,
    ResetPasswordForm,
    UserLoginForm,
    UserProfileForm,
    UserRegistrationForm,
    VerifyOTPForm,
)
from .models import UserProfile

DEFAULT_PANEL_PREFS = {
    'theme': 'warm',
    'accent': 'amber',
    'density': 'comfortable',
    'show_tips': True,
}


def user_login(request):
    """Authenticate a StudioFlow user via email or username."""
    if request.user.is_authenticated:
        return redirect('accounts:user_panel')

    next_url = request.GET.get('next') or request.POST.get('next') or ''

    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            identifier = form.cleaned_data['identifier'].strip()
            password = form.cleaned_data['password']

            User = get_user_model()
            username = identifier
            if '@' in identifier:
                matched_user = User.objects.filter(email__iexact=identifier).first()
                if matched_user:
                    username = matched_user.username

            user = authenticate(request, username=username, password=password)
            if user is None:
                form.add_error(None, 'Invalid email/username or password.')
            else:
                login(request, user)
                messages.success(request, f'Welcome back, {user.first_name or user.username}!')
                if next_url.startswith('/'):
                    return redirect(next_url)
                return redirect('accounts:user_panel')
    else:
        form = UserLoginForm()

    return render(request, 'accounts/login.html', {'form': form, 'next': next_url})


def user_register(request):
    """Register a new StudioFlow user with name, email, mobile, and password."""
    if request.user.is_authenticated:
        return redirect('accounts:user_panel')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            User = get_user_model()
            email = form.cleaned_data['email']
            name = form.cleaned_data['name'].strip()
            mobile = form.cleaned_data['mobile']
            password = form.cleaned_data['password']

            user = User.objects.create_user(
                username=email,
                email=email,
                password=password,
                first_name=name,
            )
            UserProfile.objects.create(user=user, mobile=mobile)
            messages.success(request, f'Account created for {name}! Please sign in to continue.')
            return redirect('accounts:login')
    else:
        form = UserRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def user_logout(request):
    """Log out the current user."""
    logout(request)
    messages.success(request, 'You have been signed out.')
    return redirect('accounts:login')


@login_required(login_url='/accounts/login/')
def user_profile(request):
    """Display and edit the logged-in user's profile details."""
    profile = getattr(request.user, 'profile', None)
    if request.method == 'POST':
        form = UserProfileForm(request.POST, user=request.user)
        if form.is_valid():
            request.user.first_name = form.cleaned_data['name'].strip()
            request.user.email = form.cleaned_data['email']
            request.user.save(update_fields=['first_name', 'email'])
            UserProfile.objects.update_or_create(
                user=request.user,
                defaults={'mobile': form.cleaned_data['mobile']},
            )
            messages.success(request, 'Profile updated successfully.')
            return redirect('accounts:profile')
    else:
        form = UserProfileForm(
            user=request.user,
            initial={
                'name': request.user.first_name or request.user.username,
                'email': request.user.email,
                'mobile': profile.mobile if profile else '',
            },
        )

    return render(
        request,
        'accounts/profile.html',
        {'profile': profile, 'form': form},
    )


def forgot_password(request):
    """Generate and send a 6-digit OTP for password reset."""
    if request.method == 'POST':
        form = ForgotPasswordForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            otp = f'{secrets.randbelow(900000) + 100000}'
            request.session['reset_otp'] = otp
            request.session['reset_email'] = email
            request.session['reset_otp_expires'] = int(time.time()) + 600
            request.session['reset_otp_verified'] = False

            send_mail(
                subject='StudioFlow Password Reset OTP',
                message=f'Your StudioFlow password reset OTP is: {otp}. It is valid for 10 minutes.',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=True,
            )
            messages.success(request, f'A 6-digit OTP has been sent to {email}.')
            return redirect('accounts:verify_otp')
    else:
        form = ForgotPasswordForm()

    return render(request, 'accounts/forgot_password.html', {'form': form})


def verify_otp(request):
    """Verify the 6-digit OTP stored in session."""
    reset_email = request.session.get('reset_email')
    stored_otp = request.session.get('reset_otp')
    expires_at = request.session.get('reset_otp_expires', 0)

    if not reset_email or not stored_otp:
        messages.error(request, 'Please request a password reset OTP first.')
        return redirect('accounts:forgot_password')

    if request.method == 'POST':
        form = VerifyOTPForm(request.POST)
        if form.is_valid():
            if int(time.time()) > expires_at:
                form.add_error('otp', 'OTP has expired. Please request a new one.')
            elif form.cleaned_data['otp'] != stored_otp:
                form.add_error('otp', 'Invalid OTP. Please check and try again.')
            else:
                request.session['reset_otp_verified'] = True
                messages.success(request, 'OTP verified. Please set your new password.')
                return redirect('accounts:reset_password')
    else:
        form = VerifyOTPForm()

    return render(
        request,
        'accounts/verify_otp.html',
        {
            'form': form,
            'reset_email': reset_email,
            'demo_otp': stored_otp if settings.DEBUG else None,
        },
    )


def reset_password(request):
    """Reset the user's password after OTP verification."""
    reset_email = request.session.get('reset_email')
    otp_verified = request.session.get('reset_otp_verified', False)

    if not reset_email or not otp_verified:
        messages.error(request, 'Please verify your OTP before resetting your password.')
        return redirect('accounts:forgot_password')

    if request.method == 'POST':
        form = ResetPasswordForm(request.POST)
        if form.is_valid():
            User = get_user_model()
            user = User.objects.filter(email__iexact=reset_email).first()
            if user is None:
                messages.error(request, 'User account not found.')
                return redirect('accounts:forgot_password')

            user.set_password(form.cleaned_data['new_password'])
            user.save()

            for key in ('reset_otp', 'reset_email', 'reset_otp_expires', 'reset_otp_verified'):
                request.session.pop(key, None)

            messages.success(request, 'Password reset successful! You can now sign in.')
            return redirect('accounts:login')
    else:
        form = ResetPasswordForm()

    return render(request, 'accounts/reset_password.html', {'form': form, 'reset_email': reset_email})


def user_panel(request):
    """Display and customize the StudioFlow User Panel."""
    if request.method == 'POST':
        if 'reset_prefs' in request.POST:
            for key, value in DEFAULT_PANEL_PREFS.items():
                request.session[f'panel_{key}'] = value
            messages.success(request, 'Panel customization reset to defaults.')
            return redirect('accounts:user_panel')

        form = PanelCustomizeForm(request.POST)
        if form.is_valid():
            request.session['panel_theme'] = form.cleaned_data['theme']
            request.session['panel_accent'] = form.cleaned_data['accent']
            request.session['panel_density'] = form.cleaned_data['density']
            request.session['panel_show_tips'] = form.cleaned_data['show_tips']
            messages.success(request, 'User Panel preferences saved.')
            return redirect('accounts:user_panel')
    else:
        initial = {
            key: request.session.get(f'panel_{key}', default)
            for key, default in DEFAULT_PANEL_PREFS.items()
        }
        form = PanelCustomizeForm(initial=initial)

    upcoming_sessions = [
        {
            'title': 'Portrait Photography Session',
            'date': 'Tomorrow, 10:30 AM',
            'specialist': 'Aarav Mehta',
            'status': 'Confirmed',
        },
        {
            'title': 'Creative Direction Consult',
            'date': 'Friday, 03:00 PM',
            'specialist': 'Neha Sharma',
            'status': 'Pending',
        },
    ]
    show_tips = request.session.get('panel_show_tips', True)
    return render(
        request,
        'accounts/user_panel.html',
        {
            'upcoming_sessions': upcoming_sessions,
            'customize_form': form,
            'show_tips': show_tips,
        },
    )
