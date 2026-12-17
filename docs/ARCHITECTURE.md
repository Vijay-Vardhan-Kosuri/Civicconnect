# CivicConnect Architecture

## Overview
CivicConnect uses a decoupled client-server architecture:
- **Frontend SPA**: React + Vite + Tailwind CSS communicating via REST (`/api/*`) and WebSockets (`/ws/notifications/`).
- **Backend API**: Django REST Framework with Simple JWT authentication, `django-filter`, and `drf-spectacular` OpenAPI generation.
- **Async & Real-Time Layer**: Django Channels (WebSocket notifications) and Celery + Redis (periodic SLA breach detection and escalation).
- **Primary Persistence**: MySQL 8.0 with normalized tables, foreign keys, composite indexes, and transactional state transitions.

## Backend Modular Apps
1. `apps.core`: `TimeStampedModel`, `SoftDeleteModel`, `SystemSetting`, pagination, exception handler, health check, `seed_demo_data`.
2. `apps.accounts`: Custom `User`, `Role`, `Permission`, `UserRole`, `UserSession`, JWT auth, lockout protection.
3. `apps.locations`: `Municipality`, `Zone`, `Ward`.
4. `apps.departments`: `Department` with live complaint statistics and officer workload queries.
5. `apps.citizens`: `CitizenProfile` and citizen dashboard aggregation.
6. `apps.complaints`: `ComplaintCategory`, `ComplaintSubcategory`, `Complaint`, `ComplaintStatusHistory`, and strict 14-state transition machine.
7. `apps.assignments`: `ComplaintAssignment` and `AssignmentHistory`.
8. `apps.field_operations`: `FieldOfficerActivity` and `ResolutionSubmission`.
9. `apps.documents`: `ComplaintAttachment` with MIME type and size validation.
10. `apps.notifications`: `Notification`, `NotificationPreference`, WebSocket consumer, SMTP/SMS integration hooks.
11. `apps.feedback`: `Feedback` and `ComplaintReview` (ombudsman review).
12. `apps.escalation`: `SLAPolicy` (calendar & working hours), `EscalationRule`, `EscalationEvent`, Celery beat tasks.
13. `apps.analytics`: Aggregated metrics and CSV/Excel/PDF report exports.
14. `apps.audit`: Immutable `AuditLog` and `AuditContextMiddleware`.
