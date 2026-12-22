from django.shortcuts import render


def staff_list(request):
    """Display studio staff and specialists."""
    team = [
        {
            'initials': 'AR',
            'name': 'Aarav Mehta',
            'role': 'Lead Photographer',
            'specialty': 'Portraits & Editorial Lighting',
            'status': 'Available Today',
        },
        {
            'initials': 'NS',
            'name': 'Neha Sharma',
            'role': 'Creative Producer',
            'specialty': 'Brand Lookbooks & Set Styling',
            'status': 'Available This Week',
        },
        {
            'initials': 'DK',
            'name': 'Dev Kapoor',
            'role': 'Sound Engineer',
            'specialty': 'Podcast & Acoustic Mastering',
            'status': 'Available Today',
        },
    ]
    return render(request, 'staff/staff_list.html', {'team': team})
