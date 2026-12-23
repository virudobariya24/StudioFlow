from django.shortcuts import render


def service_list(request):
    """Display available studio services."""
    services = [
        {
            'name': 'Portrait Photography Session',
            'category': 'Photography',
            'duration': '60 mins',
            'price': '₹2,499',
            'description': 'Studio lighting portrait session with edited digital deliverables.',
        },
        {
            'name': 'Brand Lookbook Shoot',
            'category': 'Production',
            'duration': '120 mins',
            'price': '₹5,999',
            'description': 'Full creative setup for product and apparel lookbooks.',
        },
        {
            'name': 'Audio & Podcast Recording',
            'category': 'Audio',
            'duration': '90 mins',
            'price': '₹3,499',
            'description': 'Acoustically treated room with multi-track vocal capture.',
        },
        {
            'name': 'Creative Direction Consult',
            'category': 'Consulting',
            'duration': '45 mins',
            'price': '₹1,499',
            'description': 'One-on-one session planning for upcoming studio productions.',
        },
    ]
    return render(request, 'services/service_list.html', {'services': services})
