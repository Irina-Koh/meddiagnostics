# МедДиагностика

Сайт компании медицинской диагностики на **Django** и **Bootstrap 5** с подключённой админкой,
личным кабинетом пациента, онлайн-записью и хранением данных в **PostgreSQL**.

## Возможности

- **Главная страница** — описание компании, популярные услуги, контакты, форма обратной связи.
- **О компании** — история (таймлайн), миссия, ценности, команда врачей.
- **Услуги и цены** — каталог категорий, поиск, карточки услуг, подробное описание, подготовка
  к исследованию, длительность и стоимость.
- **Контакты** — адрес, встроенная карта OpenStreetMap, телефоны, email, часы работы, форма связи.
- **Личный кабинет** — регистрация и вход по email, редактирование профиля, запись на приём
  с выбором свободного времени, история записей с отменой, результаты диагностики.
- **Админка Django** — пользователи и роли, услуги и категории, врачи, ценности и вехи истории,
  записи со статусами и массовыми действиями, результаты диагностики, сообщения с сайта
  и единая страница редактирования текстов/контактов сайта.

## Структура проекта

```text
meddiagnostics/
├── config/                 # Настройки, URLs, WSGI/ASGI
│   ├── settings.py
│   └── urls.py
├── apps/
│   ├── accounts/           # Кастомная модель пользователя, регистрация, вход, профиль
│   ├── about/              # Врачи, ценности, вехи истории, страница «О компании»
│   ├── services/           # Категории и услуги, каталог и карточка услуги
│   ├── appointments/       # Записи, свободные слоты, результаты диагностики
│   └── core/               # Главная, контакты, настройки сайта, сообщения, seed_demo
│       └── management/commands/seed_demo.py
├── templates/              # Базовый шаблон, страницы и include-блоки
├── static/
│   ├── vendor/             # Локальные Bootstrap CSS/JS (без CDN)
│   ├── css/style.css       # Собственные стили
│   ├── js/main.js          # Динамическая загрузка свободного времени записи
│   └── images/             # SVG-иллюстрация для главной страницы
├── media/                  # Загруженные изображения и файлы результатов
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── requirements.txt
├── manage.py
└── README.md
```

## Запуск через Docker Compose (рекомендуется)

1. Скопируйте `.env.example` в `.env` и при необходимости измените параметры:

   ```powershell
   Copy-Item .env.example .env
   ```

2. Соберите и запустите контейнеры:

   ```powershell
   docker compose up --build -d
   ```

3. Примените миграции (обычно выполняются автоматически при старте `web`):

   ```powershell
   docker compose exec web python manage.py migrate
   ```

4. Заполните демонстрационными данными:

   ```powershell
   docker compose exec web python manage.py seed_demo
   ```

5. Создайте суперпользователя для входа в админку:

   ```powershell
   docker compose exec web python manage.py createsuperuser
   ```

Сайт: <http://localhost:8000>, админка: <http://localhost:8000/admin/>.

Остановка: `docker compose down` (данные PostgreSQL сохраняются в volume `postgres_data`).

## Локальный запуск без Docker

Требуются Python 3.12+ и PostgreSQL. Установите зависимости и создайте `.env`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

В `.env` укажите `DB_HOST=localhost` и ваши учётные данные PostgreSQL, затем:

```powershell
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```

Если PostgreSQL недоступен, для быстрой проверки интерфейса можно временно использовать SQLite:

```powershell
$env:DB_ENGINE='django.db.backends.sqlite3'
$env:DB_NAME='db.sqlite3'
```

> Для боевого использования остаётся PostgreSQL — это значение по умолчанию.

## Демо-доступы

После `seed_demo` доступен пациент:

- Email: `patient@example.com`
- Пароль: `Demo12345!`

Демо-данные идемпотентны: повторный запуск команды не создаёт дубликаты.

## Тесты и проверки

```powershell
$env:DB_ENGINE='django.db.backends.sqlite3'
python manage.py check
python manage.py test
python -m compileall -q apps config
```

## Админка

В `/admin/` доступны разделы:

- **Пользователи** — роли (пациент, врач, администратор), контактные данные.
- **Медицинские услуги** — категории, цены, длительность, описание, подготовка.
- **Записи на приём** — статусы, фильтры, действия «подтвердить/выполнить/отменить».
- **Результаты диагностики** — публикация файлов и заключений в личном кабинете пациента.
- **О компании** — врачи, ценности, вехи истории.
- **Настройки сайта** — единая запись с текстами, телефонами, адресом, картой и изображением.
- **Сообщения с сайта** — обработка заявок из форм обратной связи.

## Качество кода и Git

Код написан в стиле PEP8 (отступы 4 пробела, строки до 88–100 символов, докстринги
модулей и классов). Bootstrap подключён локально из `static/vendor`, поэтому сайт работает
без доступа к CDN.

Проект инициализирован как локальный Git-репозиторий с начальным коммитом. Чтобы разместить
код в удалённом репозитории:

```powershell
git remote add origin https://github.com/<пользователь>/<репозиторий>.git
git branch -M main
git push -u origin main
```

## CI/CD и развёртывание на Yandex Cloud

В `.github/workflows/` настроены два workflow:

- **`ci.yml`** — при каждом push в `main` и во всех pull request: `manage.py check`,
  `makemigrations --check`, 25 автотестов, `pycodestyle` и `docker compose config`.
- **`deploy.yml`** — при push в `main` (или запуске `workflow_dispatch`): по SSH обновляет
  репозиторий на ВМ, пересобирает и поднимает контейнеры, применяет миграции,
  запускает идемпотентный `seed_demo` и проверяет доступность сайта.

Секреты репозитория для деплоя (`Settings → Secrets and variables → Actions`):

| Секрет | Значение |
|---|---|
| `VM_HOST` | `81.26.189.232` |
| `VM_USER` | `irina` |
| `VM_PORT` | `22` |
| `VM_SSH_KEY` | приватный SSH-ключ пользователя `irina` на ВМ (без пароля) |

Первоначальная настройка ВМ (Ubuntu, Docker + Docker Compose):

```bash
git clone https://github.com/Irina-Koh/meddiagnostics.git /home/irina/meddiagnostics
cd /home/irina/meddiagnostics
cp .env.example .env
# задайте SECRET_KEY, DB_PASSWORD, WEB_PORT=8001,
# ALLOWED_HOSTS=81.26.189.232,localhost,127.0.0.1,
# CSRF_TRUSTED_ORIGINS=http://81.26.189.232:8001
chmod 600 .env
docker compose --env-file .env up -d --build
docker compose --env-file .env exec -T web python manage.py migrate --noinput
docker compose --env-file .env exec -T web python manage.py seed_demo
docker compose --env-file .env exec -T web python manage.py createsuperuser
```

Сайт: `http://81.26.189.232:8001`, админка: `/admin/`. В консоли Yandex Cloud
необходимо разрешить входящий TCP-порт **8001** в Security Group ВМ.

## Примечания

- Встроенная карта использует OpenStreetMap; адрес встраивания меняется в «Настройках сайта».
- Загрузка файлов результатов доступна администратору через админку; файлы хранятся в `media/`.
  Публично отдаются только изображения сайта и врачей (`/media/site/`, `/media/doctors/`),
  а файлы результатов выдаются только владельцу через личный кабинет.
- При развёртывании обязательно задайте собственный `SECRET_KEY` (сгенерировать:
  `python -c "import secrets; print(secrets.token_urlsafe(50))"`), `DEBUG=0` и корректные
  `ALLOWED_HOSTS`: при `DEBUG=0` без `SECRET_KEY` запуск завершится ошибкой.
  Для HTTPS-развёртывания включите `SECURE_SSL_REDIRECT=1`, `SESSION_COOKIE_SECURE=1`,
  `CSRF_COOKIE_SECURE=1` и `SECURE_HSTS_SECONDS=31536000`.
- Файлы результатов диагностики проверяются по расширению (`.pdf`, `.png`, `.jpg`,
  `.jpeg`, `.txt`, `.doc`, `.docx`) и размеру (до 10 МБ); массовые действия в админке
  проходят полную валидацию перед сохранением.
