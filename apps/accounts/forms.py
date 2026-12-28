"""Forms for registration, authentication and profile editing."""

from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm,
    UserChangeForm,
    UserCreationForm,
)

from .models import CustomUser


class StyledFormMixin:
    """Apply the same Bootstrap classes to every visible field."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")


class CustomUserCreationForm(StyledFormMixin, UserCreationForm):
    """Registration (and admin creation) form using email as the login."""

    class Meta:
        model = CustomUser
        fields = (
            "email",
            "first_name",
            "last_name",
            "patronymic",
            "phone",
            "role",
        )

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = user.email
        if commit:
            user.save()
        return user


class PublicRegistrationForm(CustomUserCreationForm):
    """Public sign-up never lets a visitor choose a privileged role."""

    class Meta:
        model = CustomUser
        fields = (
            "email",
            "first_name",
            "last_name",
            "patronymic",
            "phone",
        )


class CustomUserChangeForm(StyledFormMixin, UserChangeForm):
    """Admin form for editing an existing user."""

    class Meta:
        model = CustomUser
        fields = "__all__"


class LoginForm(StyledFormMixin, AuthenticationForm):
    """Authentication form that uses email as the username field."""

    def __init__(self, request=None, *args, **kwargs):
        super().__init__(request, *args, **kwargs)
        self.fields["username"].label = "Email"
        self.fields["username"].widget.attrs.update(
            {"type": "email", "autocomplete": "email"}
        )
        self.fields["password"].widget.attrs["autocomplete"] = (
            "current-password"
        )


class ProfileForm(StyledFormMixin, forms.ModelForm):
    """Personal data editing form."""

    class Meta:
        model = CustomUser
        fields = (
            "first_name",
            "last_name",
            "patronymic",
            "email",
            "phone",
            "date_of_birth",
        )
        widgets = {
            "date_of_birth": forms.DateInput(attrs={"type": "date"}),
        }

    def save(self, commit=True):
        """Keep the username (used by Django internals) in sync with email."""
        user = super().save(commit=False)
        user.username = user.email
        if commit:
            user.save()
            self.save_m2m()
        return user
