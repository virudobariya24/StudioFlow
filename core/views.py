from django.shortcuts import render


def home(request):
    """Render the StudioFlow home page."""
    return render(request, 'core/home.html')
