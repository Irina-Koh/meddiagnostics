"""Tests for appointment booking and visibility of results."""

import tempfile
from datetime import timedelta
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.about.models import Doctor
from apps.services.models import Service, ServiceCategory

from .models import (
    RESULT_MAX_FILE_SIZE,
    Appointment,
    DiagnosticResult,
    validate_result_file_size,
)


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

    def test_result_file_download_is_private(self):
        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                result = DiagnosticResult.objects.create(
                    user=self.user, title="Мой результат", is_published=True
                )
                result.file.save("report.txt", ContentFile(b"report body"))
                url = reverse("appointments:result_download", args=[result.pk])

                self.client.logout()
                self.assertEqual(self.client.get(url).status_code, 302)

                self.client.force_login(self.other_user)
                self.assertEqual(self.client.get(url).status_code, 404)

                self.client.force_login(self.user)
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(
                    b"".join(response.streaming_content), b"report body"
                )
                self.assertIn("attachment", response["Content-Disposition"])

    def test_public_media_rejects_private_results(self):
        self.assertEqual(
            self.client.get("/media/results/2026/01/report.txt").status_code,
            404,
        )

    def test_public_media_serves_doctor_photos(self):
        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                folder = Path(media_root) / "doctors"
                folder.mkdir()
                (folder / "photo.svg").write_text("<svg></svg>", encoding="utf-8")
                response = self.client.get("/media/doctors/photo.svg")
                self.assertEqual(response.status_code, 200)
                self.assertEqual(b"".join(response.streaming_content), b"<svg></svg>")


class ResultFileValidationTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            email="patient@example.com", password="StrongPass123!"
        )

    def test_disallowed_file_extension_is_rejected(self):
        result = DiagnosticResult(
            user=self.user,
            title="Отчёт",
            file=SimpleUploadedFile("payload.exe", b"MZ"),
        )
        with self.assertRaises(ValidationError) as context:
            result.full_clean()
        self.assertIn("file", context.exception.message_dict)

    def test_oversized_file_is_rejected(self):
        with self.assertRaises(ValidationError):
            validate_result_file_size(
                SimpleUploadedFile("big.pdf", b"x" * (RESULT_MAX_FILE_SIZE + 1))
            )


class AdminBulkActionTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.admin = user_model.objects.create_superuser(
            email="admin@example.com", password="StrongPass123!"
        )
        self.user = user_model.objects.create_user(
            email="patient@example.com", password="StrongPass123!"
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
        self.date = timezone.localdate() + timedelta(days=3)
        self.client.force_login(self.admin)

    def _run_action(self, action, appointment_pks):
        return self.client.post(
            "/admin/appointments/appointment/",
            {
                "action": action,
                "_selected_action": [str(pk) for pk in appointment_pks],
            },
            follow=True,
        )

    def test_bulk_confirm_rejects_invalid_appointments(self):
        valid = Appointment.objects.create(
            user=self.user,
            service=self.service,
            doctor=self.doctor,
            date=self.date,
            time="11:00",
        )
        # Bypass model validation to emulate an invalid legacy record.
        invalid = Appointment.objects.create(
            user=self.user,
            service=self.service,
            doctor=self.doctor,
            date=self.date,
            time="06:00",
        )

        response = self._run_action("mark_confirmed", [valid.pk, invalid.pk])
        self.assertEqual(response.status_code, 200)
        valid.refresh_from_db()
        invalid.refresh_from_db()
        self.assertEqual(valid.status, Appointment.Status.CONFIRMED)
        self.assertEqual(invalid.status, Appointment.Status.NEW)
        self.assertTrue(
            any(
                f"Запись #{invalid.pk}" in str(message)
                for message in response.context["messages"]
            )
        )

    def test_bulk_completed_allows_past_appointments(self):
        past = Appointment.objects.create(
            user=self.user,
            service=self.service,
            doctor=self.doctor,
            date=timezone.localdate() - timedelta(days=2),
            time="11:00",
        )
        response = self._run_action("mark_completed", [past.pk])
        self.assertEqual(response.status_code, 200)
        past.refresh_from_db()
        self.assertEqual(past.status, Appointment.Status.COMPLETED)
