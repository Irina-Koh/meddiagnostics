"""Custom user model for patients, doctors and administrators."""

from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models
from django.utils.translation import gettext_lazy as _


class CustomUserManager(UserManager):
    """User manager that authenticates by email instead of username."""

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError(_("Введите email"))
        email = self.normalize_email(email)
        extra_fields.setdefault("username", email)
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", CustomUser.Role.ADMIN)
        if not extra_fields.get("is_staff"):
            raise ValueError(_("Суперпользователь должен быть staff"))
        if not extra_fields.get("is_superuser"):
            raise ValueError(_("Суперпользователь должен быть superuser"))
        return self.create_user(email, password, **extra_fields)


class CustomUser(AbstractUser):
    """Site user with a role and contact details."""

    class Role(models.TextChoices):
        PATIENT = "patient", _("Пациент")
        DOCTOR = "doctor", _("Врач")
        ADMIN = "admin", _("Администратор")

    email = models.EmailField(_("Email"), unique=True)
    patronymic = models.CharField(_("Отчество"), max_length=150, blank=True)
    phone = models.CharField(_("Телефон"), max_length=30, blank=True)
    date_of_birth = models.DateField(_("Дата рождения"), null=True, blank=True)
    role = models.CharField(
        _("Роль"),
        max_length=20,
        choices=Role.choices,
        default=Role.PATIENT,
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []
    objects = CustomUserManager()

    class Meta:
        verbose_name = _("Пользователь")
        verbose_name_plural = _("Пользователи")

    def __str__(self):
        return self.get_full_name() or self.email

    def save(self, *args, **kwargs):
        if self.email and not self.username:
            self.username = self.email
        super().save(*args, **kwargs)
