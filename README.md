# CivicConnect – Citizen Grievance Portal

CivicConnect is a centralized, production-style civic grievance management platform enabling citizens to report municipal infrastructure and public service issues, track resolution progress in real time, and submit post-resolution feedback—while equipping municipal administrators, department heads, field officers, and independent grievance reviewers with role-isolated workflows, SLA tracking, automated escalations, interactive maps, and analytics.

## Problem Statement & Objectives
- Replace fragmented, opaque complaint channels with a single verifiable grievance lifecycle (`CC-YYYY-NNNNNN`).
- Enforce strict 6-role Role-Based Access Control (RBAC) with municipal and department data isolation.
- Track configurable Service Level Agreements (SLAs) and automatically escalate overdue cases.
- Provide actionable analytics with CSV, Excel, and PDF exports.

## Technology Stack
- **Frontend**: React 18, Vite, Tailwind CSS, React Router, Axios, React Hook Form, Zod, Recharts, Lucide React, Leaflet & OpenStreetMap.
- **Backend**: Python, Django 5.2, Django REST Framework, Simple JWT, Django Filter, Django CORS Headers, Django Channels, Celery, Redis, drf-spectacular (OpenAPI/Swagger).
- **Database**: MySQL 8.0 (`utf8mb4`, `STRICT_TRANS_TABLES`).
- **Testing**: Pytest, Pytest-Django, Vitest, React Testing Library, Playwright.
- **DevOps**: Docker, Docker Compose, GitHub Actions CI/CD.

## Folder Structure
```text
CivicConnect/
├── .github/workflows/       # ci.yml, backend-tests.yml, frontend-tests.yml, code-quality.yml
├── backend/
│   ├── config/              # Settings (base, dev, prod, testing), urls, asgi, wsgi, celery
│   ├── apps/                # 14 modular Django apps (accounts, citizens, departments, ...)
│   ├── tests/               # Pytest suite (unit & integration)
│   ├── requirements/        # base.txt, dev.txt, prod.txt
│   └── manage.py
├── frontend/
│   ├── src/                 # api, components, contexts, layouts, pages, routes, services, validations
│   └── tests/               # Vitest unit/integration tests + Playwright E2E tests
├── docker/                  # Dockerfiles & Nginx reverse proxy config
├── docs/                    # Architecture, DB design, RBAC, API, Testing, Deployment, User Guide
├── docker-compose.yml
└── .env.example
```

## Quick Start (Local Development)

### 1. Environment Variables
```bash
cp .env.example .env
# Update DB_NAME, DB_USER, DB_PASSWORD, DJANGO_SECRET_KEY in .env
```

### 2. MySQL 8.0 Setup
```sql
CREATE DATABASE civicconnect_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'civicconnect_user'@'localhost' IDENTIFIED BY 'your_strong_password';
GRANT ALL PRIVILEGES ON civicconnect_db.* TO 'civicconnect_user'@'localhost';
FLUSH PRIVILEGES;
```

### 3. Backend Setup
```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate | Linux/macOS: source venv/bin/activate
pip install -r requirements/dev.txt
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver 127.0.0.1:8000
```

### 4. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

- **Frontend URL**: `http://127.0.0.1:5173`
- **Backend API**: `http://127.0.0.1:8000/api/`
- **Swagger / OpenAPI Docs**: `http://127.0.0.1:8000/api/docs/`

## Running Tests
```bash
# Backend
cd backend && pytest

# Frontend Unit & Integration
cd frontend && npm test

# Frontend E2E (Playwright)
cd frontend && npm run test:e2e
```

## Documentation Index
- [Architecture](docs/ARCHITECTURE.md)
- [Database Design](docs/DATABASE_DESIGN.md)
- [RBAC & Permissions](docs/RBAC.md)
- [API Documentation](docs/API_DOCUMENTATION.md)
- [Testing Guide](docs/TESTING.md)
- [Deployment Guide](docs/DEPLOYMENT.md)
- [User Guide & Demo Credentials](docs/USER_GUIDE.md)
