from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import ContactForm


def home(request):
    """Render the StudioFlow home page."""
    return render(request, 'core/home.html')


def about(request):
    """Render the StudioFlow About Us page."""
    highlights = [
        {'title': 'Curated Studio Spaces', 'desc': 'Acoustically treated rooms, natural & studio lighting setups, and ready-to-shoot backdrops.'},
        {'title': 'Transparent INR Pricing', 'desc': 'Clear package pricing in Indian Rupees with no hidden studio charges.'},
        {'title': 'Dedicated Specialists', 'desc': 'Experienced photographers, producers, and sound engineers supporting every session.'},
    ]
    return render(request, 'core/about.html', {'highlights': highlights})


def contact(request):
    """Render and process the StudioFlow Contact Us page."""
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            sender_name = form.cleaned_data['name']
            messages.success(
                request,
                f'Thank you, {sender_name}! Your message has been received by the StudioFlow team.',
            )
            return redirect('core:contact')
    else:
        form = ContactForm()

    return render(request, 'core/contact.html', {'form': form})
