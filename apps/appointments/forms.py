"""Forms for booking an appointment."""

from django import forms

from apps.about.models import Doctor
from apps.services.models import Service

from .models import Appointment


class AppointmentForm(forms.ModelForm):
    """Booking form limited to active services and doctors."""

    class Meta:
        model = Appointment
        fields = ("service", "doctor", "date", "time", "notes")
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
            "time": forms.TimeInput(attrs={"type": "time", "step": "1800"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }
        labels = {
            "service": "Услуга",
            "doctor": "Врач (необязательно)",
            "date": "Дата",
            "time": "Время",
            "notes": "Комментарий",
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        if user is not None:
            self.instance.user = user
        self.fields["service"].queryset = Service.objects.filter(is_active=True)
        self.fields["doctor"].queryset = Doctor.objects.filter(is_active=True)
        self.fields["doctor"].required = False
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
        self.fields["doctor"].widget.attrs["class"] = "form-select"
        self.fields["service"].widget.attrs["class"] = "form-select"
