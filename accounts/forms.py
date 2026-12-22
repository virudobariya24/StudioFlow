from django import forms

THEME_CHOICES = [
    ('warm', 'Warm Studio (Light)'),
    ('slate', 'Soft Slate'),
    ('midnight', 'Midnight Studio (Dark)'),
]

ACCENT_CHOICES = [
    ('amber', 'Amber Gold'),
    ('indigo', 'Royal Indigo'),
    ('emerald', 'Emerald Green'),
    ('coral', 'Studio Coral'),
]

DENSITY_CHOICES = [
    ('comfortable', 'Comfortable'),
    ('compact', 'Compact'),
]


class PanelCustomizeForm(forms.Form):
    """Form for customizing the StudioFlow User Panel appearance."""

    theme = forms.ChoiceField(
        choices=THEME_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control', 'id': 'id_panel_theme'}),
    )
    accent = forms.ChoiceField(
        choices=ACCENT_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control', 'id': 'id_panel_accent'}),
    )
    density = forms.ChoiceField(
        choices=DENSITY_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control', 'id': 'id_panel_density'}),
    )
    show_tips = forms.BooleanField(
        required=False,
        label='Show Studio Tips Widget',
    )
