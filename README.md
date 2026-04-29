# 🏦 Справочник банков второго уровня РК

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11-blue?logo=python" alt="Python">
  <img src="https://img.shields.io/badge/Django-4.2-green?logo=django" alt="Django">
  <img src="https://img.shields.io/badge/Nuxt-3-00DC82?logo=nuxt.js" alt="Nuxt">
  <img src="https://img.shields.io/badge/PostgreSQL-17-336791?logo=postgresql" alt="PostgreSQL">
  <img src="https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker" alt="Docker">
</p>

Веб-приложение для отображения актуальной информации о банках второго уровня Республики Казахстан. Данные автоматически парсятся с официального портала [egov.kz](https://egov.kz/cms/ru/articles/banks).

---

## 📖 Содержание

- [Технологический стек](#-технологический-стек)
- [Быстрый старт](#️-быстрый-старт)
- [Функциональность](#-функциональность)
- [API Endpoints](#-api-endpoints)
- [Обновление данных](#-обновление-данных)
- [Структура проекта](#-структура-проекта)
- [Docker команды](#-docker-команды)
- [Разработка](#-разработка)
- [Лицензия](#-лицензия)

---

## 🛠 Технологический стек

| Слой | Технология |
|------|-----------|
| **Backend** | Python 3.11 / Django 4.2 / Django REST Framework |
| **Frontend** | Nuxt 3 / Vue 3 / Tailwind CSS |
| **База данных** | PostgreSQL 17 |
| **Авторизация** | JWT (access + refresh токены) |
| **Парсинг** | requests + BeautifulSoup4 |
| **Контейнеризация** | Docker / Docker Compose |
| **Инструменты** | PGAdmin 4 |

---

## ⚡️ Быстрый старт

### Требования

- [Docker](https://docs.docker.com/get-docker/) >= 20.10
- [Docker Compose](https://docs.docker.com/compose/install/) >= 2.0

### 1. Клонировать репозиторий

```bash
git clone https://github.com/Natooa/kz-banks-directory.git
cd kz-banks-directory
```

### 2. Настроить переменные окружения

```bash
cp backend/.env.example backend/.env
```

Отредактируйте `backend/.env`:

```env
# Django
SECRET_KEY=your-secret-key-here
DEBUG=True

# PostgreSQL
DB_NAME=banks_db
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=db
DB_PORT=5432
```

> ⚠️ **Важно:** Для production измените `SECRET_KEY` и установите `DEBUG=False`

### 3. Запустить проект

```bash
docker-compose up --build
```

При первом запуске автоматически:
1. ✅ Применяются миграции базы данных
2. 🌐 Запускается парсер egov.kz — банки загружаются в БД
3. 🚀 Стартуют все сервисы

### 4. Открыть в браузере

| Сервис | URL | Описание |
|--------|-----|----------|
| 🌐 Frontend | http://localhost:3000 | Веб-интерфейс приложения |
| ⚙️ Backend API | http://localhost:8000/api/ | REST API |
| 🔧 Django Admin | http://localhost:8000/admin/ | Админ-панель Django |
| 🗄️ PGAdmin | http://localhost:5050 | Администрирование PostgreSQL |

### 5. Создать суперпользователя

```bash
docker-compose exec backend python manage.py createsuperuser
```

---

## 📋 Функциональность

### 🔐 Авторизация
- Регистрация новых пользователей
- Вход по email + пароль
- JWT access/refresh токены
- Автоматическое обновление токена при истечении

### 📊 Список банков
- Таблица с названием, БИН, лицензией, статусом
- Полнотекстовый поиск по названию и БИН
- Фильтрация по статусу (действующий / недействующий)
- Пагинация результатов

### 🏛️ Карточка банка
- Логотип / аватар банка
- Полное название, БИН, номер лицензии, дата выдачи
- Статус, юридический адрес, официальный сайт
- Руководитель, учредители, банковские холдинги

### 🔄 Парсинг данных
- Кнопка **«Обновить с egov.kz»** в интерфейсе
- Автоматический парсинг при старте контейнера
- Ручной запуск через management command

---

## 🌐 API Endpoints

### Авторизация

| Метод | Endpoint | Описание | Auth |
|-------|----------|----------|------|
| `POST` | `/api/auth/register/` | Регистрация пользователя | — |
| `POST` | `/api/auth/login/` | Получить токены | — |
| `POST` | `/api/auth/refresh/` | Обновить access token | — |

### Банки

| Метод | Endpoint | Описание | Auth |
|-------|----------|----------|------|
| `GET` | `/api/banks/` | Список банков | ✅ |
| `GET` | `/api/banks/?search=kaspi` | Поиск по названию | ✅ |
| `GET` | `/api/banks/?status=active` | Фильтр по статусу | ✅ |
| `GET` | `/api/banks/{id}/` | Детали банка | ✅ |
| `POST` | `/api/banks/parse/` | Запустить парсинг | ✅ |

### Примеры запросов

```bash
# Получить токен
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password"}'

# Получить список банков
curl http://localhost:8000/api/banks/ \
  -H "Authorization: Bearer <access_token>"
```

---

## 🔄 Обновление данных

### Через интерфейс
На главной странице нажмите кнопку **«Обновить с egov.kz»**.

### Через командную строку

```bash
docker-compose exec backend python manage.py parse_banks
```

### Источник данных
Данные берутся с портала [egov.kz](https://egov.kz/cms/ru/articles/banks) — официальный источник АРРФР РК (Агентство по регулированию и развитию финансового рынка).

---

## 📁 Структура проекта

```
kz-banks-directory/
├── backend/                    # Django приложение
│   ├── config/                 # Настройки Django
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   ├── users/                  # Приложение авторизации
│   │   ├── models.py           # Модель пользователя
│   │   ├── serializers.py      # Сериализаторы DRF
│   │   ├── views.py            # API views
│   │   └── urls.py             # URL маршруты
│   ├── banks/                  # Приложение банков
│   │   ├── models.py           # Модель банка
│   │   ├── serializers.py      # Сериализаторы
│   │   ├── views.py            # API views
│   │   ├── pagination.py       # Настройки пагинации
│   │   ├── services/
│   │   │   └── egov_parser.py  # Парсер egov.kz
│   │   └── management/
│   │       └── commands/
│   │           └── parse_banks.py
│   ├── entrypoint.sh           # Скрипт запуска контейнера
│   ├── requirements.txt        # Python зависимости
│   └── Dockerfile
├── frontend/                   # Nuxt 3 приложение
│   ├── pages/
│   │   ├── index.vue           # Главная — список банков
│   │   ├── login.vue           # Страница авторизации
│   │   └── banks/
│   │       └── [id].vue        # Карточка банка
│   ├── stores/
│   │   └── auth.ts             # Pinia store авторизации
│   ├── composables/
│   │   └── useApi.ts           # Composable для API запросов
│   ├── middleware/
│   │   └── auth.ts             # Middleware авторизации
│   ├── nuxt.config.ts
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## 🐳 Docker команды

### Основные

```bash
# Запустить все сервисы
docker-compose up --build

# Запустить в фоновом режиме
docker-compose up -d --build

# Остановить сервисы
docker-compose down

# Остановить и удалить volumes (очистить БД)
docker-compose down -v
```

### Логи и отладка

```bash
# Все логи
docker-compose logs -f

# Логи конкретного сервиса
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f db
```

### Выполнение команд

```bash
# Django management commands
docker-compose exec backend python manage.py parse_banks
docker-compose exec backend python manage.py createsuperuser
docker-compose exec backend python manage.py makemigrations
docker-compose exec backend python manage.py migrate

# Доступ к shell
docker-compose exec backend python manage.py shell
docker-compose exec db psql -U postgres -d banks_db
```

---

## 💻 Разработка

### Локальный запуск без Docker

#### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Настроить .env с DB_HOST=localhost
python manage.py migrate
python manage.py parse_banks
python manage.py runserver
```

#### Frontend

```bash
cd frontend
npm install
npm run dev
```

### Тестирование

```bash
# Backend тесты
docker-compose exec backend python manage.py test

# Frontend линтинг
cd frontend && npm run lint
```

---

## 🤝 Вклад в проект

1. Форкните репозиторий
2. Создайте feature branch (`git checkout -b feature/amazing-feature`)
3. Зафиксируйте изменения (`git commit -m 'Add amazing feature'`)
4. Отправьте в branch (`git push origin feature/amazing-feature`)
5. Откройте Pull Request

---

## 📝 Лицензия

Распространяется под лицензией MIT. См. файл `LICENSE` для получения дополнительной информации.

---

## 👤 Автор

**Natooa** — [GitHub](https://github.com/Natooa)

Сделано с ❤️ в Казахстане 🇰🇿