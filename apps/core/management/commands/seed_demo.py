"""Fill the database with demo content for development."""

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.about.models import Doctor, Milestone, Value
from apps.appointments.models import Appointment, DiagnosticResult
from apps.services.models import Service, ServiceCategory

from ...models import SiteSettings

CATEGORIES = [
    {
        "name": "Лабораторные исследования",
        "slug": "laboratory",
        "description": "Биохимия, гематология, гормоны и микроэлементы.",
        "icon": "icon-flask",
        "order": 1,
    },
    {
        "name": "Инструментальная диагностика",
        "slug": "instrumental",
        "description": "УЗИ, ЭКГ, рентген и современные методы визуализации.",
        "icon": "icon-scan",
        "order": 2,
    },
    {
        "name": "Профилактические программы",
        "slug": "checkup",
        "description": "Комплексные обследования для разных возрастных групп.",
        "icon": "icon-heart",
        "order": 3,
    },
]

SERVICES = [
    (
        "laboratory",
        "Общий анализ крови",
        "Оценка состояния организма по основным показателям крови.",
        "Показатели гемоглобина, лейкоцитов, тромбоцитов и других клеток.",
        "Сдавать натощак, за 8–12 часов до исследования исключить пищу.",
        890,
        20,
        "icon-flask",
        True,
    ),
    (
        "laboratory",
        "Биохимический анализ крови",
        "Расширенная оценка работы печени, почек и обмена веществ.",
        "Определение ферментов, белков, липидов, глюкозы и креатинина.",
        "Натощак, за сутки исключить алкоголь и интенсивные нагрузки.",
        1690,
        25,
        "icon-flask",
        True,
    ),
    (
        "laboratory",
        "Анализ на гормоны щитовидной железы",
        "ТТГ, Т3 и Т4 для оценки функции щитовидной железы.",
        "Помогает выявить гипо- и гипертиреоз на ранней стадии.",
        "Натощак, при приёме гормонов — по назначению врача.",
        2490,
        25,
        "icon-flask",
        True,
    ),
    (
        "instrumental",
        "УЗИ органов брюшной полости",
        "Безопасное исследование печени, желчного пузыря, поджелудочной железы.",
        "Позволяет обнаружить изменения структуры органов и новообразования.",
        "Натощак, за 3 дня исключить газообразующие продукты.",
        2290,
        40,
        "icon-scan",
        True,
    ),
    (
        "instrumental",
        "ЭКГ с расшифровкой",
        "Электрокардиограмма с консультацией кардиолога.",
        "Оценка ритма и работы сердца, выявление ишемических изменений.",
        "Не требует специальной подготовки.",
        1290,
        30,
        "icon-heart",
        True,
    ),
    (
        "instrumental",
        "Рентген грудной клетки",
        "Исследование лёгких и сердца с цифровым снимком.",
        "Используется для диагностики пневмонии и других заболеваний.",
        "Не требует специальной подготовки.",
        1790,
        30,
        "icon-scan",
        False,
    ),
    (
        "checkup",
        "Чек-ап «Базовый»",
        "Комплекс базовых анализов и УЗИ для оценки здоровья.",
        "Включает общий и биохимический анализы крови, анализ мочи и УЗИ.",
        "Натощак, подходит для пациентов от 18 лет.",
        5990,
        90,
        "icon-check",
        True,
    ),
    (
        "checkup",
        "Чек-ап «Оптимальный»",
        "Расширенная программа с участием терапевта и кардиолога.",
        "Включает лабораторные тесты, УЗИ, ЭКГ и консультации врачей.",
        "Натощак, заранее сообщите о принимаемых препаратах.",
        9990,
        150,
        "icon-check",
        False,
    ),
]

SERVICE_SLUGS = {
    "Общий анализ крови": "general-blood-test",
    "Биохимический анализ крови": "blood-biochemistry",
    "Анализ на гормоны щитовидной железы": "thyroid-hormones",
    "УЗИ органов брюшной полости": "abdominal-ultrasound",
    "ЭКГ с расшифровкой": "ekg",
    "Рентген грудной клетки": "chest-xray",
    "Чек-ап «Базовый»": "checkup-basic",
    "Чек-ап «Оптимальный»": "checkup-optimal",
}

DOCTORS = [
    (
        "Анна Сергеевна Волкова",
        "Заведующая диагностическим отделением",
        "Терапия, лабораторная диагностика",
        18,
        "Кандидат медицинских наук. Специализируется на ранней диагностике "
        "заболеваний и интерпретации сложных лабораторных результатов.",
        1,
    ),
    (
        "Михаил Андреевич Орлов",
        "Врач ультразвуковой диагностики",
        "УЗИ, абдоминальная диагностика",
        12,
        "Провёл более 10 000 исследований и постоянно повышает квалификацию "
        "в области современных методов визуализации.",
        2,
    ),
    (
        "Елена Викторовна Смирнова",
        "Кардиолог",
        "Кардиология, функциональная диагностика",
        15,
        "Занимается диагностикой сердечно-сосудистых заболеваний "
        "и подбором индивидуальных программ наблюдения.",
        3,
    ),
    (
        "Дмитрий Павлович Кузнецов",
        "Врач клинической лабораторной диагностики",
        "Лабораторная диагностика, биохимия",
        9,
        "Отвечает за качество лабораторных исследований и внедрение "
        "новых методов анализа в работу центра.",
        4,
    ),
]

VALUES = [
    (
        "Точность",
        "Используем сертифицированное оборудование и двойной контроль результатов.",
        "icon-check",
        1,
    ),
    (
        "Забота",
        "Объясняем каждый этап обследования и помогаем пройти его без стресса.",
        "icon-heart",
        2,
    ),
    (
        "Технологии",
        "Внедряем современные методы диагностики и цифровую выдачу результатов.",
        "icon-flask",
        3,
    ),
    (
        "Открытость",
        "Честные цены, понятные сроки и прозрачные правила работы с пациентами.",
        "icon-shield",
        4,
    ),
]

MILESTONES = [
    (2011, "Открытие лаборатории", "Первая лаборатория и три специалиста.", 1),
    (2015, "Расширение услуг", "Добавлены УЗИ и функциональная диагностика.", 2),
    (
        2019,
        "Второй филиал",
        "Открыт диагностический центр в северной части города.",
        3,
    ),
    (
        2024,
        "Цифровые результаты",
        "Запущен личный кабинет с электронными результатами.",
        4,
    ),
]


class Command(BaseCommand):
    help = "Create demo services, doctors, page content and a test patient."

    def handle(self, *args, **options):
        category_map = {}
        for item in CATEGORIES:
            category, _ = ServiceCategory.objects.get_or_create(
                slug=item["slug"], defaults=item
            )
            category_map[item["slug"]] = category

        for (
            category_slug,
            name,
            short_description,
            description,
            preparation,
            price,
            duration,
            icon,
            popular,
        ) in SERVICES:
            slug = SERVICE_SLUGS[name]
            service, created = Service.objects.get_or_create(
                name=name,
                defaults={
                    "slug": slug,
                    "category": category_map[category_slug],
                    "short_description": short_description,
                    "description": description,
                    "preparation": preparation,
                    "price": price,
                    "duration_minutes": duration,
                    "icon": icon,
                    "is_popular": popular,
                },
            )
            if not created and service.slug != slug:
                service.slug = slug
                service.save(update_fields=["slug"])

        for name, position, specialization, years, bio, order in DOCTORS:
            Doctor.objects.get_or_create(
                full_name=name,
                defaults={
                    "position": position,
                    "specialization": specialization,
                    "experience_years": years,
                    "bio": bio,
                    "order": order,
                },
            )

        for title, description, icon, order in VALUES:
            Value.objects.get_or_create(
                title=title,
                defaults={
                    "description": description,
                    "icon": icon,
                    "order": order,
                },
            )

        for year, title, description, order in MILESTONES:
            Milestone.objects.get_or_create(
                year=str(year),
                defaults={
                    "title": title,
                    "description": description,
                    "order": order,
                },
            )

        site = SiteSettings.load()
        site.site_name = "МедДиагностика"
        site.save()

        user_model = get_user_model()
        user, created = user_model.objects.get_or_create(
            email="patient@example.com",
            defaults={
                "username": "patient@example.com",
                "first_name": "Иван",
                "last_name": "Петров",
                "phone": "+7 (999) 123-45-67",
            },
        )
        if created:
            user.set_password("Demo12345!")
            user.save()

        service = Service.objects.filter(is_active=True).first()
        if service:
            appointment, _ = Appointment.objects.get_or_create(
                user=user,
                service=service,
                date=timezone.localdate() + timedelta(days=3),
                time="10:00",
                defaults={"status": Appointment.Status.CONFIRMED},
            )
            DiagnosticResult.objects.get_or_create(
                user=user,
                appointment=appointment,
                title="Заключение терапевта",
                defaults={
                    "description": (
                        "Результаты в пределах нормы. Рекомендовано "
                        "наблюдение в динамике."
                    ),
                },
            )

        self.stdout.write(self.style.SUCCESS("Демо-данные успешно добавлены."))
