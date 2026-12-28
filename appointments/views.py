from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import AppointmentRequestForm, SERVICE_CHOICES


def appointments_index(request):
    """Display appointment booking form and studio booking guidelines."""
    if request.method == 'POST':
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
        initial = {'service_name': selected_service} if selected_service in valid_services else None
        form = AppointmentRequestForm(initial=initial)

    return render(request, 'appointments/appointments.html', {'form': form})
