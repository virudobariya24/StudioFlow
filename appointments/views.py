from django.contrib import messages
from django.shortcuts import redirect, render
from django.urls import reverse

from .forms import AppointmentRequestForm, SERVICE_CHOICES


def appointments_index(request):
    """Display appointment booking page; require login to book."""
    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(request, 'Please log in to book an appointment.')
            return redirect(f"{reverse('accounts:login')}?next={reverse('appointments:index')}")

        form = AppointmentRequestForm(request.POST)
        if form.is_valid():
            customer_name = form.cleaned_data['customer_name']
            service_name = form.cleaned_data['service_name']
            preferred_date = form.cleaned_data['preferred_date']
            messages.success(
                request,
                f'Appointment request received for {customer_name} ({service_name} on {preferred_date}).',
            )
            return redirect('appointments:index')
    else:
        selected_service = request.GET.get('service', '')
        valid_services = {choice[0] for choice in SERVICE_CHOICES}
        initial = {}
        if selected_service in valid_services:
            initial['service_name'] = selected_service
        if request.user.is_authenticated:
            if request.user.first_name:
                initial['customer_name'] = request.user.first_name
            if request.user.email:
                initial['customer_email'] = request.user.email
        form = AppointmentRequestForm(initial=initial or None)

    return render(request, 'appointments/appointments.html', {'form': form})
