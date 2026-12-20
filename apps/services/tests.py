"""Tests for the service catalogue."""

from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from .models import Service, ServiceCategory


class ServicePagesTests(TestCase):
    def setUp(self):
        self.category = ServiceCategory.objects.create(
            name="Лаборатория", slug="laboratory"
        )
        self.service = Service.objects.create(
            category=self.category,
            name="Общий анализ крови",
            slug="general-blood-test",
            short_description="Базовое исследование крови.",
            description="Подробное описание исследования.",
            price=Decimal("890.00"),
        )

    def test_service_list(self):
        response = self.client.get(reverse("services:list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.service.name)
        self.assertContains(response, "890 ₽")

    def test_service_detail(self):
        response = self.client.get(self.service.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Подробное описание исследования.")

    def test_search(self):
        response = self.client.get(reverse("services:list"), {"q": "крови"})
        self.assertContains(response, self.service.name)
        response = self.client.get(reverse("services:list"), {"q": "несуществующее"})
        self.assertNotContains(response, self.service.name)
