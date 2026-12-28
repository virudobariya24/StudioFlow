from django.shortcuts import render


def staff_list(request):
    """Display studio staff and specialists."""
    team = [
        {
            'initials': 'AR',
            'photo': 'images/staff/aarav.svg',
            'name': 'Aarav Mehta',
            'role': 'Lead Photographer',
            'specialty': 'Portraits & Editorial Lighting',
            'bio': '8+ years directing studio portraits, fashion editorials, and natural-light lookbooks.',
            'status': 'Available Today',
        },
        {
            'initials': 'NS',
            'photo': 'images/staff/neha.svg',
            'name': 'Neha Sharma',
            'role': 'Creative Producer',
            'specialty': 'Brand Lookbooks & Set Styling',
            'bio': 'Coordinates brand campaigns, set styling, and end-to-end production schedules.',
            'status': 'Available This Week',
        },
        {
            'initials': 'DK',
            'photo': 'images/staff/dev.svg',
            'name': 'Dev Kapoor',
            'role': 'Sound Engineer',
            'specialty': 'Podcast & Acoustic Mastering',
            'bio': 'Specializes in multi-track podcast capture, voiceovers, and studio acoustic mixing.',
            'status': 'Available Today',
        },
    ]
    return render(request, 'staff/staff_list.html', {'team': team})
