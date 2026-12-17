# Deployment Guide

## Docker Compose Deployment
1. Copy `.env.example` to `.env` and set production secrets (`DJANGO_SECRET_KEY`, `DB_PASSWORD`, `MYSQL_ROOT_PASSWORD`, `DJANGO_ALLOWED_HOSTS`).
2. Start all services (MySQL 8.0, Redis 7, Django/Daphne ASGI backend, Celery worker, Celery beat, Nginx + React frontend):
   ```bash
   docker compose up -d --build
   ```
3. Seed initial demonstration data (optional):
   ```bash
   docker compose exec backend python manage.py seed_demo_data
   ```
4. Access the portal at `http://localhost` (port 80).

## Production Security Checklist
- Set `DJANGO_DEBUG=False` and `DJANGO_SETTINGS_MODULE=config.settings.production`.
- Configure HTTPS termination in front of Nginx and set `CORS_ALLOWED_ORIGINS` and `CSRF_TRUSTED_ORIGINS` to your production domain.
- Supply real SMTP credentials (`EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`) for email notifications.
