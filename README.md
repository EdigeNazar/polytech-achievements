# Teacher Achievements Platform

Платформа достижений преподавателей — дипломный веб-проект для публикации сертификатов, профессиональных достижений и цифрового портфолио преподавателей.

## Возможности

- авторизация пользователей через Active Directory/LDAP;
- подтверждение новых пользователей администратором перед первым входом;
- публикация достижений с сертификатом, описанием и датой получения;
- просмотр общей ленты достижений;
- поиск и фильтрация по названию, описанию и типу файла;
- каталог преподавателей с поиском;
- персональные страницы преподавателей;
- отдельные страницы достижений;
- превью изображений и PDF-сертификатов прямо на сайте;
- редактирование профиля и описания достижений.

## Технологии

- Python 3
- Django
- PostgreSQL
- Bootstrap 5
- HTML/CSS/JavaScript

## Структура проекта

- `config/` — настройки Django и маршрутизация проекта
- `portfolio/` — основное приложение
- `portfolio/templates/` — HTML-шаблоны
- `portfolio/static/` — стили, изображения, favicon
- `media/` — загруженные сертификаты

## Основные страницы

- `/` — главная лента достижений
- `/teachers/` — каталог преподавателей
- `/about/` — страница о проекте
- `/profile/` — личный кабинет
- `/achievements/<id>/` — отдельная страница достижения
- `/teachers/<id>/` — страница преподавателя

## Запуск проекта

1. Активировать виртуальное окружение:

```bash
source venv/bin/activate
```

2. Применить миграции:

```bash
python manage.py migrate
```

3. Запустить сервер:

```bash
python manage.py runserver
```

## Переменные окружения

Проект поддерживает настройку через переменные окружения:

- `DJANGO_SECRET_KEY`
- `DJANGO_DEBUG`
- `DJANGO_ALLOWED_HOSTS`
- `DB_ENGINE`
- `DB_NAME`
- `DB_USER`
- `DB_PASSWORD`
- `DB_HOST`
- `DB_PORT`

### LDAP / Active Directory

По умолчанию LDAP выключен, чтобы локальная разработка работала без домена. Для боевого режима установите:

- `LDAP_AUTH_ENABLED=true`
- `AUTH_LDAP_SERVER_URI` — например `ldaps://dc01.example.local:636`
- `AUTH_LDAP_BIND_DN` — DN read-only service account
- `AUTH_LDAP_BIND_PASSWORD`
- `AUTH_LDAP_USER_SEARCH_BASE_DN` — например `OU=Users,DC=example,DC=local`
- `AUTH_LDAP_USER_SEARCH_FILTER` — по умолчанию `(sAMAccountName=%(user)s)`
- `AUTH_LDAP_GROUP_SEARCH_BASE_DN` — например `OU=Groups,DC=example,DC=local`
- `AUTH_LDAP_GROUP_SEARCH_FILTER` — по умолчанию `(objectClass=group)`
- `AUTH_LDAP_REQUIRE_GROUP_DN` — DN группы доступа, например `CN=Staff,OU=Groups,DC=example,DC=local`

Первый успешный LDAP-вход создаёт локального пользователя с `is_active=False`. Администратор должен открыть пользователя в `/admin/` и включить `is_active`, после чего вход будет разрешён.

## Назначение проекта

Сайт создан как дипломный проект для демонстрации цифровой системы учёта и презентации профессиональных достижений преподавателей колледжа.
