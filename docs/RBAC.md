# Role-Based Access Control (RBAC)

CivicConnect enforces authorization on **every** backend endpoint via DRF permission classes and object-level queryset scoping, mirrored in frontend route guards.

| Role | Code | Scope & Capabilities |
|---|---|---|
| Super Admin | `SUPER_ADMIN` | Full system access: roles, permissions, municipalities, wards, SLA policies, audit logs, settings, all complaints. |
| Municipal Admin | `MUNICIPAL_ADMIN` | Scoped to assigned `municipality`: departments, staff users, complaints, escalations, municipal analytics. |
| Department Admin | `DEPARTMENT_ADMIN` | Scoped to assigned `department`: verify/reject complaints, assign/reassign field officers, approve/reject resolutions. |
| Field Officer | `FIELD_OFFICER` | Scoped to `assigned_officer=user`: view tasks, log site investigations/progress, upload evidence, submit resolutions. |
| Citizen | `CITIZEN` | Scoped to `citizen=user`: register, submit grievances, track timeline, upload photos, reopen eligible cases, submit feedback. |
| Grievance Reviewer | `GRIEVANCE_REVIEWER` | Independent review of rejected, escalated, or disputed complaints; records formal review decisions. |
