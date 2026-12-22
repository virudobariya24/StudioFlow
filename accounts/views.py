from django.shortcuts import render


def user_panel(request):
    """Display the StudioFlow User Panel overview."""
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
    return render(
        request,
        'accounts/user_panel.html',
        {'upcoming_sessions': upcoming_sessions},
    )
