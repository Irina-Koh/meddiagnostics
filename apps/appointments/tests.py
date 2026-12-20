"""Tests for appointment booking and visibility of results."""

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.about.models import Doctor
from apps.services.models import Service, ServiceCategory

from .models import Appointment, DiagnosticResult


class AppointmentFlowTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(
            email="patient@example.com", password="StrongPass123!"
        )
        self.other_user = user_model.objects.create_user(
            email="other@example.com", password="StrongPass123!"
        )
        category = ServiceCategory.objects.create(name="УЗИ", slug="ultrasound")
        self.service = Service.objects.create(
            category=category, name="УЗИ брюшной полости", slug="us-abdomen"
        )
        self.doctor = Doctor.objects.create(
            full_name="Иванова Мария Петровна",
            position="Врач УЗД",
            specialization="УЗИ",
        )
        self.date = (timezone.localdate() + timedelta(days=3)).isoformat()
        self.client.force_login(self.user)

    def test_booking_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse("appointments:book"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response.url)

    def test_booking_creates_appointment(self):
        response = self.client.post(
            reverse("appointments:book"),
            {
                "service": self.service.pk,
                "doctor": self.doctor.pk,
                "date": self.date,
                "time": "11:00",
                "notes": "Первый приём",
            },
        )
        self.assertEqual(response.status_code, 302)
        appointment = Appointment.objects.get(user=self.user)
        self.assertEqual(appointment.status, Appointment.Status.NEW)
        self.assertEqual(appointment.service, self.service)

    def test_double_booking_is_rejected(self):
        Appointment.objects.create(
            user=self.other_user,
            service=self.service,
            doctor=self.doctor,
            date=self.date,
            time="11:00",
        )
        response = self.client.post(
            reverse("appointments:book"),
            {
                "service": self.service.pk,
                "doctor": self.doctor.pk,
                "date": self.date,
                "time": "11:00",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Appointment.objects.filter(user=self.user).exists())

    def test_available_times_excludes_busy_slots(self):
        Appointment.objects.create(
            user=self.other_user,
            service=self.service,
            doctor=self.doctor,
            date=self.date,
            time="11:00",
        )
        url = reverse(
            "appointments:available_times",
            args=[self.doctor.pk, self.date],
        )
        response = self.client.get(url)
        values = [item["value"] for item in response.json()["times"]]
        self.assertNotIn("11:00", values)
        self.assertIn("10:30", values)

    def test_results_are_visible_only_to_owner(self):
        result = DiagnosticResult.objects.create(
            user=self.user, title="Мой результат"
        )
        DiagnosticResult.objects.create(
            user=self.other_user, title="Чужой результат"
        )
        response = self.client.get(reverse("appointments:results"))
        self.assertContains(response, result.title)
        self.assertNotContains(response, "Чужой результат")
