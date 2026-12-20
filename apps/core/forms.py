"""Feedback form for the website."""

from django import forms

from .models import ContactMessage


class ContactForm(forms.ModelForm):
    """Form used on the home page and the contacts page."""

    class Meta:
        model = ContactMessage
        fields = ("name", "email", "phone", "subject", "message")
        widgets = {
            "message": forms.Textarea(attrs={"rows": 4}),
        }
        labels = {
            "name": "Ваше имя",
            "email": "Email",
            "phone": "Телефон",
            "subject": "Тема",
            "message": "Сообщение",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["phone"].required = False
        self.fields["subject"].required = False
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
