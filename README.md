# Django Course (`django_course`)

Complete runnable **Django 6.1.4** project covering **Modules 1–5** — from project setup, views, and templates through ORM relationships, authentication with server-side ownership checks, pagination, N+1 query optimization, automated tests, a JSON API endpoint, and deployment readiness checks.

Progress checklist: see [PROGRESS.md](PROGRESS.md).

## Features by Module

- **Module 1 — Foundations**
  - Isolated virtual environment (`.venv`) and Django project (`config`) + `pages` app
  - Shared layout template (`templates/base.html`) with static stylesheet (`static/css/style.css`)
  - Named URL routing (`app_name = "pages"`) for Home (`/`) and About (`/about/`)
- **Module 2 — Models & ORM**
  - `posts` app with `Tag` and `Post` models
  - Schema relationships: `Post.author` (`ForeignKey` to `AUTH_USER_MODEL`) and `Post.tags` (`ManyToManyField` to `Tag`)
  - Default ordering (`Meta.ordering = ["-created_at"]`), `__str__` methods, and initial migration (`posts/migrations/0001_initial.py`)
  - Customized Django Admin (`TagAdmin`, `PostAdmin` with `list_display`, `list_filter`, `search_fields`, `filter_horizontal`)
- **Module 3 — Forms, Auth & Ownership**
  - `PostForm` (`ModelForm`) exposing `title`, `body`, `is_published`, and `tags` — never trusts `author` from POST data
  - Built-in auth routes (`/accounts/`) plus user registration (`/accounts/signup/`)
  - Login-protected create, edit, and delete views (`@login_required`)
  - Server-side ownership enforcement (`get_object_or_404(Post, pk=pk, author=request.user)`)
  - CSRF protection on all POST forms, including POST-based logout
- **Module 4 — Architecture & Quality**
  - `post_detail` view with draft visibility restricted to the author
  - Pagination on `/posts/` (`Paginator(qs, 10)`)
  - N+1 query prevention using `select_related("author").prefetch_related("tags")`
  - `MEDIA_URL` / `MEDIA_ROOT` configured for development serving
  - Automated test suite (`posts/tests.py`) covering routing, drafts, auth, author spoofing, ownership checks, pagination, query count (`assertNumQueries(3)`), and the JSON API (`9/9 tests OK`)
- **Module 5 — API Bridge & Shipping**
  - JSON API endpoint at `/api/posts/` returning published posts with author and tags
  - Environment-variable configuration for `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `DATABASE_URL` (PostgreSQL or SQLite), and production SMTP `MAILERS`
  - `.env.example` template with no real secrets committed
  - Pinned dependencies in `requirements.txt`
  - `collectstatic` (`STATIC_ROOT = staticfiles/`) and `check --deploy` passing with `0` issues under production env vars

## Project Structure

```text
django_course/
├── .env.example
├── .gitignore
├── PROGRESS.md
├── README.md
├── manage.py
├── requirements.txt
├── config/
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── pages/
│   ├── migrations/
│   ├── templates/pages/
│   │   ├── about.html
│   │   └── home.html
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── posts/
│   ├── migrations/
│   │   └── 0001_initial.py
│   ├── templates/posts/
│   │   ├── post_confirm_delete.html
│   │   ├── post_detail.html
│   │   ├── post_form.html
│   │   └── post_list.html
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── static/
│   └── css/
│       └── style.css
└── templates/
    ├── base.html
    └── registration/
        ├── login.html
        └── signup.html
```

## Quick Start

### Windows (PowerShell)

```powershell
git clone https://github.com/Vasudevan102/django_course.git
cd django_course
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser  # optional, for /admin/
python manage.py runserver
```

> **Note:** On Windows systems where `pip.exe` is blocked by Application Control policy, always use `python -m pip ...`.

### macOS / Linux

```bash
git clone https://github.com/Vasudevan102/django_course.git
cd django_course
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser  # optional, for /admin/
python manage.py runserver
```

## Key URLs

| Page | URL | Notes |
| --- | --- | --- |
| Home | `http://127.0.0.1:8000/` | `pages:home` |
| About | `http://127.0.0.1:8000/about/` | `pages:about` |
| Posts Feed | `http://127.0.0.1:8000/posts/` | Published posts, paginated (10/page) |
| New Post | `http://127.0.0.1:8000/posts/new/` | Requires login |
| Post Detail | `http://127.0.0.1:8000/posts/<id>/` | Drafts visible only to author |
| JSON API | `http://127.0.0.1:8000/api/posts/` | Published posts JSON (`author`, `tags`) |
| Sign Up | `http://127.0.0.1:8000/accounts/signup/` | Creates user and logs in |
| Login | `http://127.0.0.1:8000/accounts/login/` | Built-in auth login |
| Admin | `http://127.0.0.1:8000/admin/` | Requires superuser |

## Environment Variables

Copy `.env.example` to `.env` (never commit `.env`) and set values for production:

| Variable | Description | Default (Local Dev) |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | Cryptographic secret key | Local insecure dev placeholder |
| `DJANGO_DEBUG` | Enable/disable debug mode | `True` |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated hostnames | `127.0.0.1,localhost` |
| `DATABASE_URL` | PostgreSQL or SQLite connection URL | Local `db.sqlite3` |
| `DJANGO_SECURE_SSL_REDIRECT` | Redirect HTTP to HTTPS when `DEBUG=False` | `True` (prod) |
| `DJANGO_SECURE_HSTS_SECONDS` | HSTS duration when `DEBUG=False` | `31536000` (prod) |
| `DJANGO_EMAIL_BACKEND` | Mailer backend | Console (dev) / SMTP (prod) |
| `DJANGO_EMAIL_HOST` | SMTP host (prod) | `localhost` |
| `DJANGO_EMAIL_PORT` | SMTP port (prod) | `587` |
| `DJANGO_EMAIL_USE_TLS` | Enable SMTP TLS (prod) | `True` |

## Verification Commands

```powershell
python manage.py check
python manage.py test
python manage.py collectstatic --noinput

# Production deployment check (example env vars)
$env:DJANGO_DEBUG="False"
$env:DJANGO_SECRET_KEY="replace-with-a-long-random-secret-key-at-least-50-chars"
$env:DJANGO_ALLOWED_HOSTS="example.com"
python manage.py check --deploy
```

## Notes

- Built with Django's built-in `JsonResponse` for `/api/posts/` so the project runs with zero third-party API dependencies. You can optionally install `djangorestframework` to extend it with DRF serializers and viewsets.
- Install `psycopg` before connecting to a PostgreSQL database via `DATABASE_URL`.
