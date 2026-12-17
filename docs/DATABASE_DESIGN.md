# Database Design

CivicConnect uses **MySQL 8.0** (`utf8mb4`, `STRICT_TRANS_TABLES`).

## Core Tables
- `cc_users`, `cc_roles`, `cc_permissions`, `cc_user_roles`, `cc_user_sessions`
- `cc_municipalities`, `cc_zones`, `cc_wards`
- `cc_departments`
- `cc_citizen_profiles`
- `cc_complaint_categories`, `cc_complaint_subcategories`, `cc_complaints`, `cc_complaint_status_history`
- `cc_complaint_assignments`, `cc_assignment_history`
- `cc_field_officer_activities`, `cc_resolution_submissions`
- `cc_complaint_attachments`
- `cc_notifications`, `cc_notification_preferences`
- `cc_feedbacks`, `cc_complaint_reviews`
- `cc_sla_policies`, `cc_escalation_rules`, `cc_escalation_events`
- `cc_audit_logs`, `cc_system_settings`

## Key Constraints & Indexes
- Unique `reference_number` (`CC-YYYY-NNNNNN`) on `cc_complaints` generated inside `transaction.atomic()` with `select_for_update()`.
- Composite indexes on `(municipality, status)`, `(department, status)`, `(citizen, status)`, `(assigned_officer, status)`, and `(ward, category)`.
- Unique constraints on `(municipality, ward_number)`, `(municipality, code)` for departments/zones, and `OneToOneField` on `Feedback.complaint` to prevent duplicate feedback.
