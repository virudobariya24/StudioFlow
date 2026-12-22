from django import forms
from django.utils import timezone


SERVICE_CHOICES = [
    ('Portrait Photography Session', 'Portrait Photography Session (60 mins)'),
    ('Brand Lookbook Shoot', 'Brand Lookbook Shoot (120 mins)'),
    ('Audio & Podcast Recording', 'Audio & Podcast Recording (90 mins)'),
    ('Creative Direction Consult', 'Creative Direction Consult (45 mins)'),
]


class AppointmentRequestForm(forms.Form):
    """Form for submitting a studio appointment request."""

    customer_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your full name'}),
    )
    customer_email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'you@example.com'}),
    )
    service_name = forms.ChoiceField(
        choices=SERVICE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
    preferred_date = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
    )
    notes = forms.CharField(
        required=False,
        max_length=400,
        widget=forms.Textarea(
            attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Optional session notes...'}
        ),
    )

    def clean_preferred_date(self):
        preferred_date = self.cleaned_data['preferred_date']
        if preferred_date < timezone.localdate():
            raise forms.ValidationError('Preferred date cannot be in the past.')
        return preferred_date
