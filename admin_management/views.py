from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.shortcuts import redirect, render

from .forms import AdminLoginForm, AdminPanelCustomizeForm

DEFAULT_ADMIN_PREFS = {
    'theme': 'warm',
    'accent': 'amber',
    'density': 'comfortable',
    'animations': 'on',
}


def admin_login(request):
    """Render and process the custom StudioFlow Admin login page."""
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('admin_management:dashboard')

    if request.method == 'POST':
        form = AdminLoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password'],
            )
            if user is None:
                form.add_error(None, 'Invalid username or password.')
            elif not user.is_staff:
                form.add_error(None, 'You do not have staff permissions for the Admin Panel.')
            else:
                login(request, user)
                messages.success(request, f'Welcome back, {user.username}.')
                return redirect('admin_management:dashboard')
    else:
        form = AdminLoginForm()

    return render(request, 'admin_management/login.html', {'form': form})


def admin_logout(request):
    """Log out of the custom StudioFlow Admin Panel."""
    logout(request)
    messages.success(request, 'Signed out of StudioFlow Admin Panel.')
    return redirect('admin_management:login')


@staff_member_required(login_url='/admin-panel/login/')
def admin_dashboard(request):
    """Display and customize the StudioFlow Admin Management Panel."""
    if request.method == 'POST':
        if 'reset_admin_prefs' in request.POST:
            for key, value in DEFAULT_ADMIN_PREFS.items():
                request.session[f'panel_{key}'] = value
            messages.success(request, 'Admin Panel customization reset to defaults.')
            return redirect('admin_management:dashboard')

        form = AdminPanelCustomizeForm(request.POST)
        if form.is_valid():
            for key in DEFAULT_ADMIN_PREFS:
                request.session[f'panel_{key}'] = form.cleaned_data[key]
            messages.success(request, 'Admin Panel customization saved.')
            return redirect('admin_management:dashboard')
    else:
        initial = {
            key: request.session.get(f'panel_{key}', default)
            for key, default in DEFAULT_ADMIN_PREFS.items()
        }
        form = AdminPanelCustomizeForm(initial=initial)

    User = get_user_model()
    recent_users = User.objects.order_by('-date_joined')[:5]
    metrics = [
        {'label': 'Registered Users', 'value': User.objects.count(), 'tag': 'Accounts'},
        {'label': 'Studio Services', 'value': 4, 'tag': 'Catalog'},
        {'label': 'Active Specialists', 'value': 3, 'tag': 'Staff'},
        {'label': 'System Status', 'value': 'Online', 'tag': 'SQLite'},
    ]
    modules = [
        {'name': 'Services Catalog', 'desc': 'Review studio packages, INR pricing, and durations.', 'url': '/services/'},
        {'name': 'Staff Directory', 'desc': 'Manage studio specialists and availability.', 'url': '/staff/'},
        {'name': 'Appointment Requests', 'desc': 'Inspect booking flow and validation rules.', 'url': '/appointments/'},
        {'name': 'User Workspace', 'desc': 'Preview the customer-facing User Panel experience.', 'url': '/accounts/panel/'},
    ]
    return render(
        request,
        'admin_management/dashboard.html',
        {
            'customize_form': form,
            'metrics': metrics,
            'modules': modules,
            'recent_users': recent_users,
        },
    )
