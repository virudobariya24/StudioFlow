from django.http import Http404
from django.shortcuts import render

STUDIO_SERVICES = [
    {
        'slug': 'portrait-photography-session',
        'name': 'Portrait Photography Session',
        'category': 'Photography',
        'duration': '60 mins',
        'price': '₹2,499',
        'specialist': 'Aarav Mehta',
        'description': 'Studio lighting portrait session with edited digital deliverables.',
        'highlights': [
            '2 studio backdrop setups with softbox lighting',
            '15 color-graded & retouched high-res photos',
            'Private online gallery delivery within 48 hours',
        ],
    },
    {
        'slug': 'brand-lookbook-shoot',
        'name': 'Brand Lookbook Shoot',
        'category': 'Production',
        'duration': '120 mins',
        'price': '₹5,999',
        'specialist': 'Neha Sharma',
        'description': 'Full creative setup for product and apparel lookbooks.',
        'highlights': [
            'Dedicated creative producer & set styling support',
            'Up to 30 edited product & lifestyle frames',
            'Tethered live preview monitor during the shoot',
        ],
    },
    {
        'slug': 'audio-podcast-recording',
        'name': 'Audio & Podcast Recording',
        'category': 'Audio',
        'duration': '90 mins',
        'price': '₹3,499',
        'specialist': 'Dev Kapoor',
        'description': 'Acoustically treated room with multi-track vocal capture.',
        'highlights': [
            'Up to 4 broadcast-grade XLR microphones',
            'Live sound engineer monitoring & noise cleanup',
            'Exported WAV + MP3 master files after session',
        ],
    },
    {
        'slug': 'creative-direction-consult',
        'name': 'Creative Direction Consult',
        'category': 'Consulting',
        'duration': '45 mins',
        'price': '₹1,499',
        'specialist': 'Neha Sharma',
        'description': 'One-on-one session planning for upcoming studio productions.',
        'highlights': [
            'Moodboard, lighting & shot-list planning',
            'Studio equipment & backdrop recommendations',
            'Custom production timeline & budget estimate',
        ],
    },
]


def service_list(request):
    """Display available studio services."""
    return render(request, 'services/service_list.html', {'services': STUDIO_SERVICES})


def service_detail(request, slug):
    """Display details for a single studio service."""
    service = next((item for item in STUDIO_SERVICES if item['slug'] == slug), None)
    if service is None:
        raise Http404('Service not found.')
    return render(request, 'services/service_detail.html', {'service': service})
