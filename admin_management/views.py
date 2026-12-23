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
        {'name': 'Services Catalog', 'desc': 'Manage studio packages, INR pricing, and durations.', 'url': '/admin-panel/services/'},
        {'name': 'Staff Directory', 'desc': 'Manage studio specialists and availability.', 'url': '/admin-panel/staff/'},
        {'name': 'Appointments', 'desc': 'Review studio booking requests and schedules.', 'url': '/admin-panel/appointments/'},
        {'name': 'Registered Users', 'desc': 'View user and staff accounts in StudioFlow.', 'url': '/admin-panel/users/'},
    ]
    chart_data = {
        'weekly_labels': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
        'weekly_bookings': [6, 9, 8, 12, 15, 18, 11],
        'weekly_revenue': [14994, 22491, 19992, 29988, 37485, 44982, 27489],
        'service_labels': ['Photography', 'Production', 'Audio', 'Consulting'],
        'service_counts': [18, 12, 9, 7],
    }
    return render(
        request,
        'admin_management/dashboard.html',
        {
            'customize_form': form,
            'metrics': metrics,
            'modules': modules,
            'recent_users': recent_users,
            'chart_data': chart_data,
        },
    )


@staff_member_required(login_url='/admin-panel/login/')
def admin_services(request):
    """Display Services Management inside the Admin Sidebar."""
    services = [
        {'name': 'Portrait Photography Session', 'category': 'Photography', 'duration': '60 mins', 'price': '₹2,499', 'status': 'Active'},
        {'name': 'Brand Lookbook Shoot', 'category': 'Production', 'duration': '120 mins', 'price': '₹5,999', 'status': 'Active'},
        {'name': 'Audio & Podcast Recording', 'category': 'Audio', 'duration': '90 mins', 'price': '₹3,499', 'status': 'Active'},
        {'name': 'Creative Direction Consult', 'category': 'Consulting', 'duration': '45 mins', 'price': '₹1,499', 'status': 'Active'},
    ]
    return render(request, 'admin_management/services.html', {'services': services})


@staff_member_required(login_url='/admin-panel/login/')
def admin_staff(request):
    """Display Staff Management inside the Admin Sidebar."""
    team = [
        {'initials': 'AR', 'name': 'Aarav Mehta', 'role': 'Lead Photographer', 'specialty': 'Portraits & Editorial Lighting', 'status': 'Available Today'},
        {'initials': 'NS', 'name': 'Neha Sharma', 'role': 'Creative Producer', 'specialty': 'Brand Lookbooks & Set Styling', 'status': 'Available This Week'},
        {'initials': 'DK', 'name': 'Dev Kapoor', 'role': 'Sound Engineer', 'specialty': 'Podcast & Acoustic Mastering', 'status': 'Available Today'},
    ]
    return render(request, 'admin_management/staff.html', {'team': team})


@staff_member_required(login_url='/admin-panel/login/')
def admin_appointments(request):
    """Display Appointments Management inside the Admin Sidebar."""
    appointments = [
        {'customer': 'Riya Patel', 'service': 'Portrait Photography Session', 'date': 'Tomorrow, 10:30 AM', 'staff': 'Aarav Mehta', 'status': 'Confirmed'},
        {'customer': 'Kabir Shah', 'service': 'Brand Lookbook Shoot', 'date': 'Friday, 02:00 PM', 'staff': 'Neha Sharma', 'status': 'Pending'},
        {'customer': 'Meera Joshi', 'service': 'Audio & Podcast Recording', 'date': 'Saturday, 11:00 AM', 'staff': 'Dev Kapoor', 'status': 'Confirmed'},
    ]
    return render(request, 'admin_management/appointments.html', {'appointments': appointments})


@staff_member_required(login_url='/admin-panel/login/')
def admin_users(request):
    """Display Registered Users inside the Admin Sidebar."""
    User = get_user_model()
    users = User.objects.order_by('-date_joined')
    return render(request, 'admin_management/users.html', {'users': users})
