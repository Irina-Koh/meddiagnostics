"""Generate the Russian-language defense presentation for MedDiagnostics."""

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
OUTPUT = ROOT.parent / "Презентация_МедДиагностика.pptx"
FONT = "Segoe UI"

# Palette
TEAL = RGBColor(0x0C, 0x55, 0x62)
TEAL_MID = RGBColor(0x14, 0x8A, 0x94)
TEAL_LIGHT = RGBColor(0xD9, 0xEF, 0xEE)
MINT = RGBColor(0xF0, 0xF8, 0xF7)
ORANGE = RGBColor(0xE8, 0x8A, 0x3C)
ORANGE_LIGHT = RGBColor(0xFD, 0xF1, 0xE5)
GREEN = RGBColor(0x2E, 0x9E, 0x6B)
GREEN_LIGHT = RGBColor(0xE7, 0xF6, 0xEE)
BG = RGBColor(0xF6, 0xFA, 0xFA)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x17, 0x2B, 0x37)
MUTED = RGBColor(0x5A, 0x71, 0x7C)
BORDER = RGBColor(0xD5, 0xE4, 0xE6)
DARK = RGBColor(0x08, 0x3D, 0x49)
DARK2 = RGBColor(0x0E, 0x5E, 0x6B)
PALE = RGBColor(0xB9, 0xDB, 0xDC)

W, H = 13.333, 7.5

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]


def rect(slide, x, y, w, h, fill, line=None, radius=True, line_width=0.75):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius:
        shp.adjustments[0] = 0.08
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_width)
    shp.shadow.inherit = False
    return shp


def oval(slide, x, y, w, h, fill, line=None):
    shp = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
    shp.shadow.inherit = False
    return shp


def textbox(slide, x, y, w, h, text, size=12, color=INK, bold=False,
            align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, italic=False, spacing=1.12):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.01)
    tf.margin_bottom = Inches(0.01)
    tf.vertical_anchor = anchor
    for idx, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        run = p.add_run()
        run.text = line
        run.font.name = FONT
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = color
    return box


def bullets(slide, x, y, w, h, items, size=11, color=INK, gap=6, marker="• ",
            marker_color=TEAL_MID, bold_prefix=False):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.01)
    tf.margin_bottom = Inches(0.01)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.line_spacing = 1.12
        if isinstance(item, tuple):
            prefix, rest = item
            r0 = p.add_run()
            r0.text = marker
            r0.font.name = FONT
            r0.font.size = Pt(size)
            r0.font.color.rgb = marker_color
            r1 = p.add_run()
            r1.text = prefix
            r1.font.name = FONT
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = color
            r2 = p.add_run()
            r2.text = rest
            r2.font.name = FONT
            r2.font.size = Pt(size)
            r2.font.color.rgb = color
        else:
            r0 = p.add_run()
            r0.text = marker + item
            r0.font.name = FONT
            r0.font.size = Pt(size)
            r0.font.bold = bold_prefix
            r0.font.color.rgb = color
    return box


def pill(slide, x, y, w, h, text, fill=TEAL_LIGHT, color=TEAL, size=9.5):
    shp = rect(slide, x, y, w, h, fill, radius=True)
    shp.adjustments[0] = 0.5
    textbox(slide, x + 0.06, y, w - 0.12, h, text, size=size, color=color,
            bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    return shp


def arrow(slide, x, y, w, h, color=TEAL_MID):
    shp = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def base_slide(section, title, subtitle=None):
    slide = prs.slides.add_slide(BLANK)
    bg = slide.background
    bg.fill.solid()
    bg.fill.fore_color.rgb = BG
    # top accent bar
    rect(slide, 0, 0, W, 0.075, TEAL, radius=False)
    textbox(slide, 0.55, 0.24, 9.5, 0.26, section.upper(), size=9.5,
            color=TEAL_MID, bold=True)
    textbox(slide, 0.55, 0.50, 12.1, 0.52, title, size=24, color=INK, bold=True)
    if subtitle:
        textbox(slide, 0.55, 1.01, 12.1, 0.32, subtitle, size=11, color=MUTED)
    # footer
    rect(slide, 0.55, 7.13, 12.23, 0.012, BORDER, radius=False)
    textbox(slide, 0.55, 7.16, 9.0, 0.24,
            "МедДиагностика  ·  Защита проекта  ·  Ирина Кох", size=8.5, color=MUTED)
    textbox(slide, 11.9, 7.16, 0.88, 0.24, f"{len(prs.slides):02d} / 15",
            size=8.5, color=MUTED, bold=True, align=PP_ALIGN.RIGHT)
    return slide


def card(slide, x, y, w, h, title, body=None, accent=TEAL_MID,
         fill=WHITE, title_size=12.5, body_size=10.5, number=None):
    rect(slide, x, y, w, h, fill, line=BORDER)
    rect(slide, x, y, 0.07, h, accent, radius=False)
    tx = x + 0.22
    if number:
        oval(slide, x + 0.18, y + 0.16, 0.34, 0.34, accent)
        textbox(slide, x + 0.18, y + 0.16, 0.34, 0.34, str(number), size=11,
                color=WHITE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        tx = x + 0.62
    textbox(slide, tx, y + 0.16, w - (tx - x) - 0.14, 0.42, title,
            size=title_size, color=INK, bold=True)
    if body:
        textbox(slide, x + 0.22, y + 0.62 if number else y + 0.58,
                w - 0.38, h - (0.70 if number else 0.66), body,
                size=body_size, color=MUTED, spacing=1.16)


def image_frame(slide, filename, x, y, w, h, caption=None, caption_h=0.36):
    """Fit screenshot inside a bordered white card, preserving its aspect ratio."""
    path = ASSETS / filename
    img_h = h - caption_h if caption else h
    rect(slide, x, y, w, h, WHITE, line=BORDER)
    with Image.open(path) as im:
        iw, ih = im.size
    ratio = iw / ih
    avail_w = w - 0.12
    avail_h = img_h - 0.12
    if avail_w / avail_h > ratio:
        ph = avail_h
        pw = ph * ratio
    else:
        pw = avail_w
        ph = pw / ratio
    px = x + (w - pw) / 2
    py = y + 0.06 + (img_h - 0.06 - ph) / 2
    slide.shapes.add_picture(str(path), Inches(px), Inches(py), Inches(pw), Inches(ph))
    if caption:
        textbox(slide, x + 0.12, y + h - caption_h + 0.03, w - 0.24, caption_h - 0.05,
                caption, size=9.5, color=TEAL, bold=True, align=PP_ALIGN.CENTER,
                anchor=MSO_ANCHOR.MIDDLE)


# ---------------------------------------------------------------------------
# 1. Title
# ---------------------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
s.background.fill.solid()
s.background.fill.fore_color.rgb = DARK
oval(s, 8.4, -1.6, 6.2, 6.2, DARK2)
oval(s, 10.2, 4.4, 4.5, 4.5, TEAL)
oval(s, -1.4, 5.2, 3.6, 3.6, DARK2)
rect(s, 0, 0, 0.14, H, ORANGE, radius=False)

pill(s, 0.75, 0.72, 2.65, 0.38, "MVP  ·  ГОТОВЫЙ ПРОЕКТ", fill=TEAL_MID, color=WHITE, size=9.5)
textbox(s, 0.75, 1.45, 6.6, 1.0, "МедДиагностика", size=42, color=WHITE, bold=True)
textbox(s, 0.75, 2.45, 6.4, 1.05,
        "Сайт компании медицинской диагностики:\nпубличный сайт, личный кабинет и админка\nс CI/CD и развёртыванием на Yandex Cloud",
        size=15.5, color=PALE, spacing=1.22)
rect(s, 0.75, 3.75, 1.3, 0.055, ORANGE, radius=False)
textbox(s, 0.75, 4.05, 6.0, 0.4, "Ирина Кох", size=18, color=WHITE, bold=True)
textbox(s, 0.75, 4.50, 6.0, 0.35, "Защита проекта  ·  29 декабря 2026", size=12.5, color=PALE)
for i, tag in enumerate(["Django 6.0", "PostgreSQL 16", "Docker Compose", "CI/CD", "Yandex Cloud"]):
    pill(s, 0.75 + i * 1.30, 5.30, 1.20, 0.34, tag, fill=DARK2, color=PALE, size=8.2)
textbox(s, 0.75, 6.65, 6.2, 0.3,
        "Решение развёрнуто: http://81.26.189.232:8001", size=10, color=PALE)

# screenshot preview on the right
rect(s, 7.35, 1.25, 5.45, 4.25, WHITE, line=PALE, line_width=1.5)
with Image.open(ASSETS / "home.png") as im:
    iw, ih = im.size
pw = 5.17
ph = pw * ih / iw
s.shapes.add_picture(str(ASSETS / "home.png"), Inches(7.49), Inches(1.39 + (3.95 - ph) / 2),
                     Inches(pw), Inches(ph))
textbox(s, 7.35, 5.62, 5.45, 0.35, "Главная страница сайта (реальный скриншот)",
        size=9.5, color=PALE, align=PP_ALIGN.CENTER)

# ---------------------------------------------------------------------------
# 2. Problem
# ---------------------------------------------------------------------------
s = base_slide("01 · Описание проблемы", "Ручной контур записи тормозит работу клиники",
               "Ситуация (S): запись по телефону и таблицам  ·  Задача (T): перевести ключевой цикл в онлайн")
problems = [
    ("Запись только по телефону",
     "Пациент зависит от часов работы регистратуры; часть звонков теряется, нагрузка на персонал высокая."),
    ("Цены и услуги не прозрачны",
     "Нет удобного каталога с описанием, подготовкой и стоимостью — клиент сравнивает предложения вручную."),
    ("Ручной журнал и ошибки слотов",
     "Двойная запись на одного врача, путаница со статусами, ручная передача данных администратору."),
    ("Результаты только лично",
     "Заключения не доступны онлайн: пациент звонит в регистратуру, персонал тратит время на выдачу."),
]
for i, (t, b) in enumerate(problems):
    card(s, 0.55, 1.52 + i * 1.18, 6.35, 1.05, t, b, accent=ORANGE if i % 2 else TEAL_MID,
         number=i + 1, title_size=12, body_size=9.8)

rect(s, 7.15, 1.52, 5.63, 4.78, WHITE, line=BORDER)
textbox(s, 7.38, 1.68, 5.2, 0.32, "Оценка времени операций: до / после", size=12.5,
        color=INK, bold=True)
bars = [
    ("Запись пациента", "5–10 мин", "< 1 мин", 0.92, 0.12, "−85%"),
    ("Обработка заявки", "10–15 мин", "1–2 мин", 0.95, 0.16, "−85%"),
    ("Обновление цены", "15–30 мин + код", "1–2 мин", 1.0, 0.14, "−90%"),
]
for i, (label, before, after, bw1, bw2, delta) in enumerate(bars):
    y = 2.20 + i * 1.18
    textbox(s, 7.38, y, 3.4, 0.25, label, size=10.5, color=INK, bold=True)
    pill(s, 11.85, y - 0.02, 0.72, 0.26, delta, fill=GREEN_LIGHT, color=GREEN, size=9)
    # before bar
    textbox(s, 7.38, y + 0.30, 1.25, 0.22, before, size=9, color=MUTED)
    rect(s, 8.65, y + 0.32, 3.9 * bw1, 0.19, ORANGE_LIGHT, line=ORANGE, radius=True)
    # after bar
    textbox(s, 7.38, y + 0.58, 1.25, 0.22, after, size=9, color=GREEN, bold=True)
    rect(s, 8.65, y + 0.60, 3.9 * bw2 + 0.35, 0.19, GREEN_LIGHT, line=GREEN, radius=True)

textbox(s, 7.38, 5.78, 5.2, 0.42,
        "Оценочные значения для пилота на основе ручного процесса; фактические замеры — после внедрения.",
        size=8.7, color=MUTED, italic=True)
pill(s, 0.55, 6.50, 4.10, 0.36, "Решение: единый онлайн-контур «услуга → запись → результат»",
     fill=TEAL_LIGHT, color=TEAL, size=9.5)

# ---------------------------------------------------------------------------
# 3. Concept & MVP
# ---------------------------------------------------------------------------
s = base_slide("02 · Концепция решения", "Выбор версии продукта: MVP с полным сквозным циклом",
               "Не «витрина», а рабочий сервис: каждая ключевая функция реализована, защищена и покрыта тестами")
rect(s, 0.55, 1.44, 12.23, 0.62, MINT, line=TEAL_LIGHT)
textbox(s, 0.78, 1.54, 11.8, 0.44,
        "MVP выбран осознанно: фокус на сценариях «найти услугу → записаться → получить результат» "
        "позволяет быстро проверить ценность и затем расширять систему без переделки ядра.",
        size=11, color=TEAL, bold=True, anchor=MSO_ANCHOR.MIDDLE)
concepts = [
    ("Публичный сайт",
     "Главная, «О компании» (история, ценности, врачи), каталог услуг с поиском и ценами, контакты с картой, формы связи.", TEAL_MID),
    ("Личный кабинет",
     "Регистрация и вход по email, профиль, онлайн-запись на свободные слоты, история и отмена, результаты диагностики.", ORANGE),
    ("Админка Django",
     "Единая точка редактирования текстов/контактов, услуги и цены, врачи, статусы записей, загрузка результатов, заявки.", TEAL_MID),
    ("Инфраструктура",
     "PostgreSQL, Docker Compose (web + db), GitHub Actions (CI/CD), деплой на ВМ Yandex Cloud :8001, приватные медфайлы.", ORANGE),
]
for i, (t, b, col) in enumerate(concepts):
    card(s, 0.55 + i * 3.10, 2.30, 2.93, 2.60, t, b, accent=col,
         number=i + 1, title_size=12.5, body_size=10.3)
textbox(s, 0.55, 5.18, 12.2, 0.30, "Тезисы из ТЗ, закрытые в первой итерации", size=12, color=INK, bold=True)
for i, txt in enumerate([
    "Адаптивная вёрстка и собственный фирменный стиль",
    "Модели данных и админка для всех разделов",
    "Контейнеризация, CI/CD и деплой на Yandex Cloud",
    "Автотесты и проверки качества в GitHub Actions",
]):
    x = 0.55 + (i % 2) * 6.15
    y = 5.56 + (i // 2) * 0.52
    rect(s, x, y, 6.0, 0.42, WHITE, line=BORDER)
    oval(s, x + 0.13, y + 0.12, 0.18, 0.18, GREEN)
    textbox(s, x + 0.42, y + 0.05, 5.45, 0.32, txt, size=10.3, color=INK, anchor=MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------------------
# 4. Stack & architecture
# ---------------------------------------------------------------------------
s = base_slide("03 · Техническое описание", "Архитектура: модульный монолит Django в Docker Compose")
# browser
rect(s, 0.55, 1.48, 2.45, 1.02, WHITE, line=TEAL_MID, line_width=1.25)
textbox(s, 0.70, 1.58, 2.15, 0.28, "Браузер пациента", size=12, color=TEAL, bold=True)
textbox(s, 0.70, 1.90, 2.15, 0.50, "Bootstrap 5.3.8 (локально)\nJS: загрузка слотов, поиск", size=9.3, color=MUTED)
arrow(s, 3.10, 1.84, 0.55, 0.30, TEAL_MID)

# web container
rect(s, 3.75, 1.30, 5.65, 3.22, WHITE, line=TEAL, line_width=1.5)
rect(s, 3.75, 1.30, 5.65, 0.42, TEAL, radius=False)
textbox(s, 3.92, 1.35, 5.3, 0.32, "Контейнер web  ·  Gunicorn 23 + WhiteNoise 6",
        size=11, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
textbox(s, 3.95, 1.84, 5.2, 0.28, "Django 6.0.6  ·  config (settings, urls, wsgi/asgi)",
        size=10.5, color=INK, bold=True)
apps = ["accounts\nавторизация", "about\nврачи, ценности", "services\nкаталог, цены",
        "appointments\nзаписи, результаты", "core\nглавная, контакты"]
for i, a in enumerate(apps):
    ax = 3.95 + i * 1.07
    rect(s, ax, 2.25, 1.00, 1.12, MINT, line=TEAL_LIGHT)
    textbox(s, ax + 0.04, 2.35, 0.92, 0.92, a, size=8.5, color=TEAL, bold=True,
            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
textbox(s, 3.95, 3.52, 5.2, 0.85,
        "templates/  ·  static/  ·  media/\nАдминка /admin/  ·  forms, validators, seed_demo",
        size=9.8, color=MUTED)

arrow(s, 9.50, 2.66, 0.55, 0.30, TEAL_MID)

# db container
rect(s, 10.15, 1.48, 2.63, 1.02, TEAL_LIGHT, line=TEAL, line_width=1.25)
textbox(s, 10.30, 1.58, 2.35, 0.28, "Контейнер db", size=12, color=TEAL, bold=True)
textbox(s, 10.30, 1.90, 2.35, 0.50, "PostgreSQL 16 Alpine\nvolume: postgres_data", size=9.5, color=INK)

# external
rect(s, 3.75, 4.75, 2.90, 0.68, ORANGE_LIGHT, line=ORANGE)
textbox(s, 3.90, 4.83, 2.60, 0.52, "OpenStreetMap\nвстроенная карта на «Контактах»",
        size=9.3, color=INK, anchor=MSO_ANCHOR.MIDDLE)
rect(s, 6.85, 4.75, 5.93, 0.68, GREEN_LIGHT, line=GREEN)
textbox(s, 7.00, 4.83, 5.65, 0.52,
        "Медиа: /media/site/, /media/doctors/ — публично; файлы результатов — только владельцу через view",
        size=9.3, color=INK, anchor=MSO_ANCHOR.MIDDLE)

textbox(s, 0.55, 5.65, 12.2, 0.28, "Обоснование выбора стека", size=12, color=INK, bold=True)
stack = [
    ("Django 6 + ORM", "админка, миграции, CSRF и права доступа «из коробки»"),
    ("PostgreSQL 16", "транзакции и ограничения целостности для слотов записи"),
    ("Docker Compose", "одинаковое окружение, запуск одной командой и деплой на ВМ"),
    ("Gunicorn + WhiteNoise", "продакшн-сервер и раздача статики без отдельного Nginx"),
]
for i, (t, b) in enumerate(stack):
    x = 0.55 + i * 3.10
    rect(s, x, 6.00, 2.93, 0.94, WHITE, line=BORDER)
    textbox(s, x + 0.14, 6.07, 2.65, 0.26, t, size=10.2, color=TEAL, bold=True)
    textbox(s, x + 0.14, 6.34, 2.65, 0.55, b, size=8.8, color=MUTED)

# ---------------------------------------------------------------------------
# 5. Data model & security
# ---------------------------------------------------------------------------
s = base_slide("03 · Техническое описание", "Модель данных, целостность и безопасность",
               "10 моделей Django  ·  ограничения на уровне БД и валидации  ·  защита медицинских данных")
rect(s, 0.55, 1.45, 6.35, 4.55, WHITE, line=BORDER)
textbox(s, 0.76, 1.58, 5.9, 0.30, "Ключевые сущности и связи", size=12.5, color=INK, bold=True)
# ER blocks
er = [
    (0.78, 2.02, 2.60, 0.72, "CustomUser", "email, role, ФИО, телефон", TEAL),
    (3.95, 2.02, 2.70, 0.72, "ServiceCategory", "название, slug, порядок", TEAL_MID),
    (0.78, 3.06, 2.60, 0.72, "Appointment", "дата, время, статус, заметки", ORANGE),
    (3.95, 3.06, 2.70, 0.72, "Service", "цена, длительность, подготовка", TEAL_MID),
    (0.78, 4.10, 2.60, 0.72, "DiagnosticResult", "заключение, файл, is_published", ORANGE),
    (3.95, 4.10, 2.70, 0.72, "Doctor", "специализация, фото, опыт", TEAL_MID),
]
for x, y, w, h, name, desc, col in er:
    rect(s, x, y, w, h, MINT if col != ORANGE else ORANGE_LIGHT, line=col)
    textbox(s, x + 0.12, y + 0.08, w - 0.24, 0.26, name, size=10.5, color=INK, bold=True)
    textbox(s, x + 0.12, y + 0.36, w - 0.24, 0.28, desc, size=8.8, color=MUTED)
# connectors
for x, y1, y2 in [(2.08, 2.74, 3.06), (2.08, 3.78, 4.10), (5.30, 2.74, 3.06), (5.30, 3.78, 4.10)]:
    rect(s, x - 0.012, y1, 0.024, y2 - y1, TEAL_MID, radius=False)
rect(s, 0.78, 5.08, 5.87, 0.68, BG, line=BORDER)
textbox(s, 0.92, 5.14, 5.6, 0.56,
        "Также: SiteSettings (тексты и контакты сайта), ContactMessage (заявки), "
        "Value и Milestone (страница «О компании»)", size=9.2, color=MUTED,
        anchor=MSO_ANCHOR.MIDDLE)

sec = [
    ("Нет двойных записей",
     "UniqueConstraint на (пациент, дата, время) и (врач, дата, время) для активных записей + clean()."),
    ("Валидация расписания",
     "Запрет прошедшей даты и времени, приём только 08:00–20:00, проверка занятых слотов."),
    ("Приватность результатов",
     "Файлы .pdf/.png/.jpg/.jpeg/.txt/.doc/.docx до 10 МБ; выдача только владельцу, публичный media закрыт."),
    ("Роли и продакшн-настройки",
     "Роли пациент/врач/администратор; DEBUG=0, обязательный SECRET_KEY, ALLOWED_HOSTS, HTTPS-флаги."),
]
for i, (t, b) in enumerate(sec):
    card(s, 7.15, 1.45 + i * 1.16, 5.63, 1.05, t, b,
         accent=GREEN if i != 2 else ORANGE, title_size=11.8, body_size=9.6)
pill(s, 7.15, 6.18, 5.63, 0.36, "Целостность обеспечивается и в коде, и на уровне БД",
     fill=TEAL_LIGHT, color=TEAL, size=9.5)

# ---------------------------------------------------------------------------
# 6. Demo: public site
# ---------------------------------------------------------------------------
s = base_slide("04 · Демонстрация решения", "Публичный сайт: каталог услуг и контент из админки")
image_frame(s, "home.png", 0.55, 1.46, 6.00, 3.95,
            "Главная: преимущества, популярные услуги, форма обратной связи")
image_frame(s, "services.png", 6.78, 1.46, 6.00, 3.95,
            "Услуги и цены: категории, поиск, длительность, стоимость")
chips = [
    "«О компании»: таймлайн, ценности, команда врачей",
    "«Контакты»: OpenStreetMap, телефоны, часы работы",
    "Карточка услуги: подготовка + переход к записи",
]
for i, txt in enumerate(chips):
    pill(s, 0.55 + i * 4.14, 5.66, 3.98, 0.42, txt, fill=MINT, color=TEAL, size=9.2)
rect(s, 0.55, 6.26, 12.23, 0.60, WHITE, line=BORDER)
textbox(s, 0.78, 6.34, 11.8, 0.44,
        "Все тексты, цены, врачи и контакты редактируются через админку — без правки кода и без привлечения разработчика.",
        size=10.8, color=INK, anchor=MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------------------
# 7. Demo: patient cabinet
# ---------------------------------------------------------------------------
s = base_slide("04 · Демонстрация решения", "Личный кабинет пациента: запись и результаты онлайн")
steps = ["Регистрация / вход по email", "Профиль", "Свободные слоты", "История и отмена", "Результаты"]
for i, st in enumerate(steps):
    x = 0.55 + i * 2.48
    rect(s, x, 1.44, 2.30, 0.42, MINT, line=TEAL_LIGHT)
    textbox(s, x + 0.05, 1.47, 2.20, 0.36, f"{i + 1}. {st}", size=9.3, color=TEAL,
            bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    if i < 4:
        arrow(s, x + 2.33, 1.53, 0.13, 0.22, TEAL_MID)

image_frame(s, "booking.png", 0.55, 2.06, 3.96, 2.72, "Онлайн-запись: свободное время")
image_frame(s, "appointments.png", 4.69, 2.06, 3.96, 2.72, "История записей и отмена")
image_frame(s, "results.png", 8.83, 2.06, 3.95, 2.72, "Результаты диагностики")

rect(s, 0.55, 5.05, 12.23, 1.75, WHITE, line=BORDER)
bullets(s, 0.80, 5.20, 11.75, 1.50, [
    ("Слоты в реальном времени: ", "JSON-эндпоинт отдаёт свободное время на выбранную дату, занятые слоты исключаются."),
    ("Защита от конфликтов: ", "одновременная запись одного пациента или врача на одно время отклоняется валидацией и БД."),
    ("Приватный доступ: ", "записи и заключения видны только владельцу аккаунта; файлы выдаются через проверенный view."),
], size=10.3, gap=8)

# ---------------------------------------------------------------------------
# 8. Demo: admin
# ---------------------------------------------------------------------------
s = base_slide("04 · Демонстрация решения", "Админка Django: управление контентом и процессами")
image_frame(s, "admin.png", 0.55, 1.46, 3.96, 2.72, "Главная админки: 7 разделов")
image_frame(s, "admin_services.png", 4.69, 1.46, 3.96, 2.72, "Услуги: цены, длительность, поиск")
image_frame(s, "admin_settings.png", 8.83, 1.46, 3.95, 2.72, "Настройки сайта: тексты и контакты")
admin_cards = [
    ("Контент без разработчика",
     "SiteSettings, врачи, ценности, вехи истории, категории и услуги — всё меняется в админке."),
    ("Записи со статусами",
     "Фильтры по дате и статусу; массовые действия «подтвердить / выполнить / отменить» с полной валидацией."),
    ("Результаты и обращения",
     "Публикация файлов заключений с проверкой типа и размера; разбор сообщений из форм сайта."),
]
for i, (t, b) in enumerate(admin_cards):
    card(s, 0.55 + i * 4.14, 4.48, 3.98, 1.75, t, b,
         accent=TEAL_MID if i != 1 else ORANGE, title_size=11.8, body_size=9.8)
textbox(s, 0.55, 6.42, 12.2, 0.35,
        "Роли: администратор ведёт контент и записи, врач привязан к слотам и результатам, пациент работает в личном кабинете.",
        size=10, color=MUTED)

# ---------------------------------------------------------------------------
# 9. Testing
# ---------------------------------------------------------------------------
s = base_slide("05 · Результаты тестирования", "25 автоматических тестов и проверки качества — 100% passed",
               "Все проверки выполняются автоматически в GitHub Actions при каждом push и pull request")
rect(s, 0.55, 1.45, 6.15, 4.90, WHITE, line=BORDER)
textbox(s, 0.78, 1.60, 5.7, 0.30, "Распределение тестов по модулям", size=12.5, color=INK, bold=True)
test_bars = [
    ("appointments", 12, "слоты, двойная запись, приватность, файлы, массовые действия"),
    ("core", 7, "публичные страницы, формы, админка, продакшн-настройки"),
    ("accounts", 3, "регистрация, вход по email, синхронизация профиля"),
    ("services", 3, "каталог, поиск, карточка услуги"),
]
maxv = 12
for i, (mod, count, desc) in enumerate(test_bars):
    y = 2.08 + i * 0.96
    textbox(s, 0.78, y, 1.6, 0.26, mod, size=10.5, color=INK, bold=True)
    textbox(s, 5.80, y, 0.70, 0.26, str(count), size=11, color=TEAL, bold=True,
            align=PP_ALIGN.RIGHT)
    rect(s, 0.78, y + 0.30, 5.72 * (count / maxv), 0.24, TEAL_MID, radius=True)
    textbox(s, 0.78, y + 0.58, 5.72, 0.28, desc, size=8.7, color=MUTED)
pill(s, 0.78, 5.88, 2.30, 0.34, "ИТОГО: 25 / 25 OK", fill=GREEN_LIGHT, color=GREEN, size=10)

rect(s, 6.95, 1.45, 5.83, 4.90, WHITE, line=BORDER)
textbox(s, 7.18, 1.60, 5.4, 0.30, "Проведенные проверки", size=12.5, color=INK, bold=True)
checks = [
    ("python manage.py test", "25 тестов, 0 Failures / 0 Errors"),
    ("python manage.py check", "0 ошибок, 0 предупреждений"),
    ("makemigrations --check --dry-run", "нет расхождений с моделями"),
    ("pycodestyle (прикладной код, ≤100)", "0 замечаний"),
    ("docker compose config --quiet", "конфигурация валидна"),
    ("Smoke-проверка страниц", "13 экранов → HTTP 200"),
    ("GitHub Actions: CI + Deploy", "успешно, автодеплой на ВМ :8001"),
]
for i, (cmd, res) in enumerate(checks):
    y = 2.06 + i * 0.50
    oval(s, 7.18, y + 0.06, 0.22, 0.22, GREEN)
    textbox(s, 7.18, y + 0.05, 0.22, 0.22, "✓", size=9.5, color=WHITE, bold=True,
            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    textbox(s, 7.52, y, 5.05, 0.24, cmd, size=9.8, color=INK, bold=True)
    textbox(s, 7.52, y + 0.25, 5.05, 0.24, res, size=9, color=GREEN)
rect(s, 7.18, 5.66, 5.36, 0.50, ORANGE_LIGHT, line=ORANGE)
textbox(s, 7.30, 5.71, 5.12, 0.40,
        "Нагрузочное тестирование не проводилось: MVP без боевого трафика; запланировано на этапе внедрения.",
        size=8.8, color=INK, anchor=MSO_ANCHOR.MIDDLE)
textbox(s, 0.55, 6.55, 12.2, 0.32,
        "Типы тестов: интеграционные (HTTP-сценарии и формы), проверки бизнес-правил и прав доступа, валидация файлов и настроек.",
        size=9.8, color=MUTED)

# ---------------------------------------------------------------------------
# 10. CI/CD and deployment on Yandex Cloud
# ---------------------------------------------------------------------------
s = base_slide("05 · CI/CD и развёртывание", "От коммита до работающего сайта на ВМ Yandex Cloud",
               "Полностью автоматизированная поставка: GitHub → GitHub Actions → сервер на порту 8001")
stages = [
    ("GitHub", "main: PR #1 и #2\nсмержены", TEAL),
    ("ci.yml", "check, миграции,\n25 тестов, PEP8, compose", TEAL_MID),
    ("deploy.yml", "SSH по ключу\nпосле успешного CI", ORANGE),
    ("ВМ Yandex Cloud", "81.26.189.232\nDocker Compose :8001", GREEN),
]
for i, (t, b, col) in enumerate(stages):
    x = 0.55 + i * 3.10
    rect(s, x, 1.48, 2.72, 1.18, WHITE, line=col, line_width=1.25)
    rect(s, x, 1.48, 2.72, 0.36, col, radius=False)
    textbox(s, x + 0.12, 1.51, 2.48, 0.30, t, size=10.6, color=WHITE, bold=True,
            anchor=MSO_ANCHOR.MIDDLE)
    textbox(s, x + 0.12, 1.92, 2.48, 0.68, b, size=9.2, color=INK, spacing=1.15)
    if i < 3:
        arrow(s, x + 2.76, 1.92, 0.30, 0.28, TEAL_MID)

rect(s, 0.55, 2.90, 6.00, 3.12, WHITE, line=BORDER)
rect(s, 0.55, 2.90, 6.00, 0.42, TEAL, radius=False)
textbox(s, 0.75, 2.94, 5.60, 0.34, "Непрерывная интеграция (ci.yml)",
        size=11.5, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
bullets(s, 0.78, 3.48, 5.55, 2.40, [
    ("Триггеры: ", "push и pull request; проверки перед слиянием в main."),
    ("Состав: ", "manage.py check, makemigrations --check, 25 тестов, pycodestyle ≤100, docker compose config."),
    ("Результат: ", "CI для PR и main завершается success — регрессии не попадают в продакшн."),
    ("История: ", "PR #1 (материалы защиты) и PR #2 (CI/CD) смержены в main."),
], size=9.8, gap=8)

rect(s, 6.78, 2.90, 6.00, 3.12, WHITE, line=BORDER)
rect(s, 6.78, 2.90, 6.00, 0.42, ORANGE, radius=False)
textbox(s, 6.98, 2.94, 5.60, 0.34, "Непрерывное развёртывание (deploy.yml)",
        size=11.5, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
bullets(s, 7.00, 3.48, 5.55, 2.40, [
    ("Триггер: ", "push в main (кроме презентации и README) + ручной запуск."),
    ("Секреты: ", "VM_HOST, VM_USER, VM_PORT, VM_SSH_KEY заданы в настройках репозитория."),
    ("На ВМ: ", "git reset --hard origin/main → docker compose up -d --build → migrate → seed_demo → healthcheck."),
    ("Изоляция: ", "TCP 8001 открыт в UFW/Security Group; проекты на 80 и 8080 не затронуты."),
], size=9.8, gap=8, marker_color=ORANGE)

rect(s, 0.55, 6.18, 12.23, 0.68, MINT, line=TEAL_LIGHT)
textbox(s, 0.78, 6.24, 11.80, 0.56,
        "Продакшн: DEBUG=0, .env (chmod 600) со случайными SECRET_KEY и DB_PASSWORD, healthcheck БД и веба. "
        "Сайт http://81.26.189.232:8001 и /admin/ проверены — HTTP 200, вход пациента и администратора работает.",
        size=9.6, color=TEAL, anchor=MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------------------
# 11. Business value (quantified)
# ---------------------------------------------------------------------------
s = base_slide("06 · Бизнес-ценность", "Количественный эффект: оценочная модель для пилота",
               "Допущения расчёта: 20 записей/день · 22 раб. дня/мес · средний чек 2 500 ₽ · ставка администратора 500 ₽/ч")
rows = [
    ("Область", "Механизм в продукте", "Оценочный эффект"),
    ("Снижение затрат", "Онлайн-запись и автопроверка слотов", "−8 мин/заявка ≈ 59 ч/мес ≈ 29 000 ₽/мес (~350 000 ₽/год)"),
    ("Рост выручки", "Запись 24/7 + прозрачный каталог цен", "+10% от 440 записей ≈ +44/мес ≈ +110 000 ₽/мес"),
    ("Сокращение времени", "Заявка онлайн вместо звонка в регистратуру", "5–10 мин → < 1 мин (−80–90%)"),
    ("Оптимизация операций", "Цены и тексты меняются в админке", "15–30 мин + код → 1–2 мин (−90%), без разработчика"),
    ("Надёжность процессов", "UniqueConstraint + валидация слотов", "0 двойных записей вместо 2–3 конфликтов/нед"),
    ("Защита данных", "Приватные результаты, белый список файлов", "Снижение риска утечки медицинской информации"),
    ("Автоматизация поставки", "GitHub Actions: CI + SSH-деплой на ВМ", "релиз по пушу в main ≈ 2 мин, без ручной выкладки"),
]
x0, y0 = 0.55, 1.46
col_w = [2.45, 4.35, 5.43]
rh = 0.58
for r_idx, row in enumerate(rows):
    y = y0 + r_idx * rh
    bg = TEAL if r_idx == 0 else (WHITE if r_idx % 2 else MINT)
    rect(s, x0, y, 12.23, rh - 0.04, bg, line=BORDER if r_idx else None, radius=False)
    cx = x0
    for c_idx, val in enumerate(row):
        color = WHITE if r_idx == 0 else (TEAL if c_idx == 2 else INK)
        bold = r_idx == 0 or c_idx in (0, 2)
        size = 10.0 if r_idx == 0 else (9.5 if c_idx == 2 else 9.7)
        textbox(s, cx + 0.14, y + 0.06, col_w[c_idx] - 0.26, rh - 0.16, val,
                size=size, color=color, bold=bold, anchor=MSO_ANCHOR.MIDDLE)
        cx += col_w[c_idx]
rect(s, 0.55, 6.22, 12.23, 0.56, ORANGE_LIGHT, line=ORANGE)
textbox(s, 0.75, 6.28, 11.85, 0.44,
        "Важно: цифры — расчётная бизнес-модель на хорошо описанных допущениях, а не фактические замеры; "
        "метрики проверяются на пилоте (следующий слайд).", size=9.7, color=INK, anchor=MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------------------
# 11. Business metrics & payback
# ---------------------------------------------------------------------------
s = base_slide("06 · Бизнес-ценность", "Модель окупаемости и KPI для замера после внедрения")
rect(s, 0.55, 1.46, 5.85, 4.92, WHITE, line=BORDER)
textbox(s, 0.78, 1.62, 5.4, 0.30, "Оценочный эффект в месяц", size=12.5, color=INK, bold=True)
metrics = [
    ("~29 000 ₽", "операционная экономия времени администратора", TEAL),
    ("~110 000 ₽", "потенциальный прирост выручки (+10% записей)", GREEN),
    ("~139 000 ₽", "суммарный эффект при допущениях пилота", ORANGE),
]
for i, (val, desc, col) in enumerate(metrics):
    y = 2.10 + i * 1.18
    rect(s, 0.78, y, 5.38, 1.02, MINT if i < 2 else ORANGE_LIGHT, line=col)
    textbox(s, 0.98, y + 0.08, 2.15, 0.48, val, size=20, color=col, bold=True,
            anchor=MSO_ANCHOR.MIDDLE)
    textbox(s, 3.10, y + 0.12, 2.90, 0.78, desc, size=9.7, color=INK,
            anchor=MSO_ANCHOR.MIDDLE)
textbox(s, 0.78, 5.72, 5.38, 0.55,
        "Срок окупаемости рассчитывается после учёта фактических затрат на хостинг, поддержку и внедрение.",
        size=9, color=MUTED)

rect(s, 6.65, 1.46, 6.13, 4.92, WHITE, line=BORDER)
textbox(s, 6.88, 1.62, 5.7, 0.30, "KPI пилота (первые 2–4 недели)", size=12.5, color=INK, bold=True)
kpis = [
    "Конверсия «посетитель → онлайн-запись»",
    "Доля онлайн-записей от всех обращений",
    "Среднее время обработки одной заявки",
    "Количество конфликтов / двойных записей",
    "Обращения в регистратуру по результатам, NPS",
]
for i, k in enumerate(kpis):
    y = 2.12 + i * 0.62
    oval(s, 6.90, y + 0.10, 0.26, 0.26, TEAL_MID)
    textbox(s, 6.90, y + 0.09, 0.26, 0.26, str(i + 1), size=9.5, color=WHITE,
            bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    textbox(s, 7.30, y + 0.03, 5.25, 0.42, k, size=10.5, color=INK, anchor=MSO_ANCHOR.MIDDLE)
rect(s, 6.88, 5.30, 5.67, 0.90, MINT, line=TEAL_LIGHT)
textbox(s, 7.02, 5.38, 5.40, 0.74,
        "STAR: S — ручная запись по телефону  →  T — автоматизировать цикл  →  "
        "A — MVP на Django + PostgreSQL + Docker + CI/CD  →  R — сервис на ВМ Yandex Cloud и модель эффекта.",
        size=9.4, color=TEAL, anchor=MSO_ANCHOR.MIDDLE)
textbox(s, 0.55, 6.58, 12.2, 0.30,
        "Бизнес-ценность для заказчика: прозрачные процессы, меньше рутины, управляемый контент и защита персональных данных.",
        size=10, color=MUTED)

# ---------------------------------------------------------------------------
# 12. Live demo script
# ---------------------------------------------------------------------------
s = base_slide("04 · Демонстрация решения", "Сценарий live-демонстрации на защите (≈ 5 минут)")
demo_steps = [
    ("0:00–0:40", "Публичный сайт", "Главная → каталог услуг → поиск → карточка услуги с ценой и подготовкой"),
    ("0:40–1:20", "Вход пациента", "patient@example.com / Demo12345! → личный кабинет и профиль"),
    ("1:20–2:20", "Онлайн-запись", "Выбор услуги, даты и свободного слота → подтверждение новой записи"),
    ("2:20–3:00", "История и отмена", "Просмотр активных записей, отмена с освобождением слота"),
    ("3:00–3:40", "Результаты", "Публикация заключения в админке → отображение только этому пациенту"),
    ("3:40–5:00", "Админка /admin/", "Изменение цены, статус записи, загрузка результата, настройки сайта"),
]
for i, (tm, title, desc) in enumerate(demo_steps):
    y = 1.48 + i * 0.78
    rect(s, 0.55, y, 8.30, 0.68, WHITE, line=BORDER)
    pill(s, 0.70, y + 0.17, 1.15, 0.34, tm, fill=TEAL_LIGHT, color=TEAL, size=9)
    textbox(s, 1.98, y + 0.06, 2.15, 0.56, title, size=10.8, color=INK, bold=True,
            anchor=MSO_ANCHOR.MIDDLE)
    textbox(s, 4.18, y + 0.06, 4.52, 0.56, desc, size=9.4, color=MUTED,
            anchor=MSO_ANCHOR.MIDDLE)

rect(s, 9.10, 1.48, 3.68, 4.36, TEAL, radius=True)
textbox(s, 9.35, 1.68, 3.20, 0.34, "Демо и запуск", size=13, color=WHITE, bold=True)
textbox(s, 9.35, 2.12, 3.20, 1.95,
        "Развёрнуто на ВМ:\n"
        "http://81.26.189.232:8001\n"
        "Админка: /admin/\n"
        "Пациент: patient@example.com\n"
        "Пароль: Demo12345!\n"
        "Админ: admin@example.com",
        size=9.0, color=WHITE, spacing=1.22)
rect(s, 9.35, 4.22, 3.18, 0.012, TEAL_MID, radius=False)
textbox(s, 9.35, 4.36, 3.20, 1.35,
        "Локально (Docker Compose):\n"
        "copy .env.example .env\n"
        "docker compose up --build -d\n"
        "migrate · seed_demo · createsuperuser\n"
        "http://localhost:8000",
        size=8.7, color=PALE, spacing=1.20)
rect(s, 0.55, 6.08, 12.23, 0.70, MINT, line=TEAL_LIGHT)
textbox(s, 0.78, 6.17, 11.8, 0.50,
        "Резервный вариант: если live-демо недоступно — показаны скриншоты всех 13 экранов (слайды 6–8) + сценарий по шагам.",
        size=10.2, color=TEAL, anchor=MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------------------
# 13. Conclusion & roadmap
# ---------------------------------------------------------------------------
s = base_slide("07 · Заключение", "Итоги работы и планы развития")
rect(s, 0.55, 1.46, 6.05, 4.90, WHITE, line=BORDER)
rect(s, 0.55, 1.46, 6.05, 0.48, GREEN, radius=False)
textbox(s, 0.78, 1.52, 5.6, 0.36, "Выполнено в версии MVP", size=12.5, color=WHITE,
        bold=True, anchor=MSO_ANCHOR.MIDDLE)
bullets(s, 0.80, 2.15, 5.55, 4.0, [
    ("Сайт компании: ", "главная, о компании, услуги и цены, контакты с картой, формы обратной связи."),
    ("Личный кабинет: ", "регистрация/вход по email, профиль, онлайн-запись по слотам, отмена, результаты."),
    ("Админка и БД: ", "10 моделей, управление контентом, статусы и массовые действия с валидацией."),
    ("Инфраструктура: ", "Docker Compose + PostgreSQL 16, локальный Bootstrap, защита медданных."),
    ("Качество: ", "25/25 автотестов, 13 экранов проверены в браузере, PEP8 и конфигурации чисты."),
    ("CI/CD и деплой: ", "GitHub Actions, ВМ Yandex Cloud :8001, PR #1 и #2 смержены в main."),
], size=9.9, gap=8)

rect(s, 6.85, 1.46, 5.93, 4.90, WHITE, line=BORDER)
rect(s, 6.85, 1.46, 5.93, 0.48, ORANGE, radius=False)
textbox(s, 7.08, 1.52, 5.5, 0.36, "Ограничения MVP и дорожная карта", size=12.5,
        color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
bullets(s, 7.10, 2.15, 5.42, 4.0, [
    ("Уведомления: ", "email/SMS о подтверждении записи и готовности результата."),
    ("Интеграции: ", "онлайн-оплата и обмен данными с ЛИС лаборатории."),
    ("Роль врача: ", "личный кабинет, управление графиком и расписанием."),
    ("Эксплуатация: ", "нагрузочные тесты, мониторинг и логирование."),
    ("Масштабирование: ", "бэкапы БД, метрики и расширение при росте нагрузки."),
], size=10.3, gap=11, marker_color=ORANGE)
rect(s, 0.55, 6.54, 12.23, 0.36, TEAL_LIGHT)
textbox(s, 0.75, 6.57, 11.85, 0.30,
        "Проект развёрнут и доступен на ВМ Yandex Cloud: http://81.26.189.232:8001 — готов к демонстрации и пилоту.",
        size=10, color=TEAL, bold=True, anchor=MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------------------
# 14. Q&A
# ---------------------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
s.background.fill.solid()
s.background.fill.fore_color.rgb = DARK
oval(s, -1.8, -1.6, 5.2, 5.2, DARK2)
oval(s, 9.6, 4.2, 5.4, 5.4, TEAL)
rect(s, 0, 0, 0.14, H, ORANGE, radius=False)
textbox(s, 0.80, 1.25, 11.7, 0.35, "СЕССИЯ ВОПРОСОВ И ОТВЕТОВ", size=11,
        color=ORANGE, bold=True)
textbox(s, 0.80, 1.80, 11.7, 0.95, "Спасибо за внимание!", size=40, color=WHITE, bold=True)
textbox(s, 0.80, 2.85, 10.5, 0.45, "Готов(а) ответить на вопросы по архитектуре, функциям и бизнес-модели",
        size=15, color=PALE)
for i, txt in enumerate(["25/25 тестов OK", "Сайт на ВМ :8001", "CI/CD + Docker"]):
    pill(s, 0.80 + i * 2.55, 3.75, 2.35, 0.42, txt, fill=DARK2, color=WHITE, size=10)
rect(s, 0.80, 4.75, 5.8, 0.012, TEAL_MID, radius=False)
textbox(s, 0.80, 5.05, 6.2, 1.10,
        "Ирина Кох\narina2009.91@mail.ru\nПроект «МедДиагностика»  ·  29 декабря 2026\nОбновлено с учётом CI/CD и деплоя",
        size=11.5, color=PALE, spacing=1.30)
textbox(s, 11.0, 6.90, 1.8, 0.28, "15 / 15", size=9, color=PALE, bold=True,
        align=PP_ALIGN.RIGHT)

prs.save(str(OUTPUT))
print("Saved:", OUTPUT, "| slides:", len(prs.slides), "| size KB:", OUTPUT.stat().st_size // 1024)
