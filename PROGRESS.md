# Django Course Progress

## Module 1 — Foundations
- [x] `.venv` created, activated & Django installed (`Django 6.1.4`)
- [x] `config` project & `pages` app created
- [x] `.gitignore` added
- [x] `"pages"` registered in `config/settings.py`
- [x] `home` and `about` views created in `pages/views.py`
- [x] `pages/urls.py` & `config/urls.py` wired with `app_name = "pages"`
- [x] `base.html`, `home.html`, `about.html` & `style.css` created
- [x] `python manage.py check` passed & `/`, `/about/` verified (`200 OK`)

## Module 2 — Models & ORM (with Schema Fixes)
- [x] `posts` app created & registered in `INSTALLED_APPS`
- [x] `Tag` model & `Post` model created with `author` FK and `tags` M2M, `Meta.ordering = ["-created_at"]`, and `__str__`
- [x] `makemigrations` & `migrate` applied cleanly (`posts/migrations/0001_initial.py`)
- [x] `TagAdmin` & `PostAdmin` registered in `posts/admin.py` (`list_display`, `list_filter`, `search_fields`, `filter_horizontal`)
- [x] `post_list` view, `posts/urls.py` (`app_name = "posts"`), and `posts/templates/posts/post_list.html` created

## Module 3 — Forms, Auth & Ownership
- [x] `PostForm` created in `posts/forms.py` (never trusts `author` from POST data)
- [x] Auth routes wired (`accounts/` via `django.contrib.auth.urls` + `accounts/signup/`)
- [x] Login & Sign Up templates created (`templates/registration/login.html`, `signup.html`)
- [x] Create, Edit & Delete views enforce `@login_required`, `request.user` author assignment, and server-side ownership checks (`404` for non-owners)
- [x] CSRF tokens & POST logout form added in templates

## Module 4 — Architecture & Quality
- [x] `post_detail` view created with draft visibility restricted to the author
- [x] Pagination added to `post_list` (`Paginator(qs, 10)`)
- [x] N+1 prevention verified via `select_related("author").prefetch_related("tags")` (`assertNumQueries(3)`)
- [x] `MEDIA_URL` & `MEDIA_ROOT` configured in `config/settings.py` & `config/urls.py`
- [x] Automated test suite (`posts/tests.py`) passing (`9/9 tests OK`)

## Module 5 — API Bridge & Shipping
- [x] JSON API endpoint added at `/api/posts/` (`JsonResponse`, published posts with author & tags)
- [x] Environment-variable configuration added (`DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `DATABASE_URL`, `MAILERS` prod SMTP)
- [x] `.env.example` created (no secrets committed)
- [x] `requirements.txt` pinned via `python -m pip freeze`
- [x] `python manage.py collectstatic --noinput` passed (`131 static files`)
- [x] `python manage.py check --deploy` passed (`0 issues` with production env vars)

