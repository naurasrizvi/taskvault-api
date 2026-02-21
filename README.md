# TaskVault

Production-ready Django REST Framework backend: secure, role-based task management with JWT auth, RBAC, rate limiting, and structured error handling.

## Features

- **JWT authentication**: register, login, refresh tokens, `GET /api/auth/me/`
- **Roles**: Admin, Manager, Employee (RBAC)
- **Tasks**: full CRUD with `title`, `description`, `priority`, `status`, `deadline`, `created_at`, `assigned_to`
- **Permissions**: Admin creates users and assigns roles; Managers create/assign tasks; Employees update task status only (no delete)
- **API**: pagination, filtering (status, priority, assigned_to), search (title, description), ordering
- **Security**: rate limiting, custom exception handler, logging for failed logins and suspicious actions
- **Database**: `select_related` for task list, indexes on status, priority, deadline, assigned_to

## Setup

```bash
# Create and activate a virtualenv, then:
pip install -r requirements.txt
cp .env.example .env
# Edit .env: set DJANGO_SECRET_KEY and other values as needed.

python manage.py migrate
python manage.py createsuperuser   # optional, for Django admin
python manage.py runserver
```

## Environment variables

See `.env.example`. Key ones:

- `DJANGO_SECRET_KEY` – required in production
- `DJANGO_DEBUG` – set `False` in production
- `DJANGO_ALLOWED_HOSTS` – comma-separated hosts
- `DB_*` – for PostgreSQL/MySQL; omit for SQLite
- `JWT_ACCESS_MINUTES`, `JWT_REFRESH_DAYS` – token lifetimes
- `THROTTLE_*` – rate limits (e.g. `50/hour`, `10/minute`)

## API overview

Base URL: `/api/`

### Auth (no JWT required)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST   | `/api/auth/` | Register (creates Employee) |
| POST   | `/api/auth/login/` | Login (returns `access` + `refresh`) |
| POST   | `/api/auth/refresh/` | Body: `{"refresh": "..."}` → new `access` |
| GET    | `/api/auth/me/` | Current user (requires Bearer token) |

### Users (Admin only)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET    | `/api/auth/users/` | List users |
| POST   | `/api/auth/users/` | Create user (set `role`) |
| GET    | `/api/auth/users/<id>/` | Retrieve user |
| PUT/PATCH | `/api/auth/users/<id>/` | Update user |
| DELETE | `/api/auth/users/<id>/` | Delete user |

### Tasks

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET    | `/api/tasks/` | List (paginated). Query: `?status=`, `?priority=`, `?assigned_to=`, `?search=`, `?ordering=` |
| POST   | `/api/tasks/` | Create (Admin/Manager only) |
| GET    | `/api/tasks/<id>/` | Retrieve |
| PUT/PATCH | `/api/tasks/<id>/` | Update (Employees: status only, own tasks) |
| DELETE | `/api/tasks/<id>/` | Delete (Admin/Manager only; Employees cannot delete) |

**Task fields**: `id`, `title`, `description`, `priority` (LOW/MEDIUM/HIGH), `status` (PENDING/IN_PROGRESS/COMPLETED), `deadline`, `created_at`, `updated_at`, `created_by`, `assigned_to`, `assigned_to_username`.

**Filter/order**: `status`, `priority`, `assigned_to` (filter); `search` (title, description); `ordering` (e.g. `-deadline`, `priority`).

## Project structure

```
taskvault/          # Django project (settings, urls, wsgi, asgi)
accounts/            # Custom User, roles, JWT auth, admin user CRUD
tasks/               # Task model, serializers, filters, viewset, permissions
core/                # Pagination, custom exception handler
```

## Production notes

- Set `DJANGO_DEBUG=False` and a strong `DJANGO_SECRET_KEY`.
- Use a real database and set `DB_*` in `.env`.
- Run `python manage.py collectstatic` if serving static files.
- Consider adding `rest_framework_simplejwt.token_blacklist` and using refresh rotation + blacklist for logout.
