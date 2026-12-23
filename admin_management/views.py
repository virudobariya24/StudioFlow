from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import get_user_model
from django.shortcuts import redirect, render

from .forms import AdminPanelCustomizeForm

DEFAULT_ADMIN_PREFS = {
    'theme': 'warm',
    'accent': 'amber',
    'density': 'comfortable',
    'animations': 'on',
}


@staff_member_required(login_url='/admin/login/')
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
    metrics = [
        {'label': 'Registered Users', 'value': User.objects.count(), 'tag': 'Accounts'},
        {'label': 'Studio Services', 'value': 4, 'tag': 'Catalog'},
        {'label': 'Active Specialists', 'value': 3, 'tag': 'Staff'},
        {'label': 'System Status', 'value': 'Online', 'tag': 'SQLite'},
    ]
    modules = [
        {'name': 'Services Management', 'desc': 'Manage studio packages, pricing, and durations.', 'url': '/services/'},
        {'name': 'Staff Directory', 'desc': 'Review studio specialists and availability.', 'url': '/staff/'},
        {'name': 'Appointment Requests', 'desc': 'Inspect booking flow and validation rules.', 'url': '/appointments/'},
        {'name': 'Django Admin Portal', 'desc': 'Full database ORM management for staff and superusers.', 'url': '/admin/'},
    ]
    return render(
        request,
        'admin_management/dashboard.html',
        {
            'customize_form': form,
            'metrics': metrics,
            'modules': modules,
        },
    )
