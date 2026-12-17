# API Documentation

Interactive OpenAPI / Swagger UI is served at:
- **Swagger UI**: `/api/docs/`
- **ReDoc**: `/api/redoc/`
- **OpenAPI Schema**: `/api/schema/`

## Primary Endpoints
- **Auth**: `POST /api/auth/register/`, `POST /api/auth/login/`, `POST /api/auth/token/refresh/`, `POST /api/auth/logout/`, `GET/PATCH /api/auth/me/`, `POST /api/auth/change-password/`
- **Locations**: `/api/locations/municipalities/`, `/api/locations/zones/`, `/api/locations/wards/`
- **Departments**: `/api/departments/`, `GET /api/departments/{id}/officers/`, `POST /api/departments/{id}/deactivate/`
- **Citizens**: `GET/PATCH /api/citizens/profile/`, `GET /api/citizens/dashboard/`
- **Complaints**: `/api/complaints/`, `POST /api/complaints/{id}/verify/`, `POST /api/complaints/{id}/reject/`, `POST /api/complaints/{id}/request-info/`, `POST /api/complaints/{id}/transition/`, `POST /api/complaints/{id}/reopen/`, `POST /api/complaints/{id}/escalate/`, `GET /api/complaints/map/`
- **Assignments**: `/api/assignments/`, `GET /api/assignments/history/`
- **Field Operations**: `GET /api/field-operations/tasks/`, `GET/POST /api/field-operations/{id}/progress/`, `POST /api/field-operations/{id}/resolution/`, `POST /api/field-operations/resolutions/{id}/approve/`, `POST /api/field-operations/resolutions/{id}/reject/`
- **Documents**: `/api/documents/` (multipart upload)
- **Notifications**: `/api/notifications/`, `PATCH /api/notifications/{id}/read/`, `POST /api/notifications/mark-all-read/`, `GET/PATCH /api/notifications/preferences/`
- **Feedback & Reviews**: `/api/feedback/`, `/api/feedback/reviews/`
- **SLA & Escalation**: `/api/escalation/policies/`, `/api/escalation/rules/`, `/api/escalation/events/`, `POST /api/escalation/run-sla-check/`
- **Analytics**: `/api/analytics/overview/`, `/api/analytics/departments/`, `/api/analytics/categories/`, `/api/analytics/wards/`, `/api/analytics/trends/`, `/api/analytics/export/?format=csv|excel|pdf`
- **Audit Logs**: `/api/audit/`
