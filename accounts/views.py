from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import PanelCustomizeForm

DEFAULT_PANEL_PREFS = {
    'theme': 'warm',
    'accent': 'amber',
    'density': 'comfortable',
    'show_tips': True,
}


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
