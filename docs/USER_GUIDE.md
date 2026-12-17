# CivicConnect User Guide & Local Demo Accounts

## Local Demonstration Accounts
Run `python manage.py seed_demo_data` to populate local demo accounts.
Default demo password (configurable via `--demo-password` or `CIVICCONNECT_DEMO_PASSWORD`): `CivicDemo@2026!`

| Role | Email |
|---|---|
| Super Admin | `superadmin@civicconnect.gov.example` |
| Municipal Admin (North) | `municipal.north@civicconnect.gov.example` |
| Municipal Admin (South) | `municipal.south@civicconnect.gov.example` |
| Department Admin (Roads) | `roads.admin@civicconnect.gov.example` |
| Department Admin (Water) | `water.admin@civicconnect.gov.example` |
| Field Officer (Roads) | `officer.roads@civicconnect.gov.example` |
| Field Officer (Water) | `officer.water@civicconnect.gov.example` |
| Grievance Reviewer | `reviewer@civicconnect.gov.example` |
| Citizen | `citizen1@example.com` |

## Standard Grievance Workflow
1. **Citizen** logs in, clicks **Submit Grievance**, picks location on the map, attaches photos, and submits to receive a `CC-YYYY-NNNNNN` reference number.
2. **Department Admin** opens the complaint, clicks **Verify**, and clicks **Assign Officer**.
3. **Field Officer** views the assignment in **Field Tasks**, logs investigation notes via **Log Progress**, and submits completion evidence via **Submit Resolution**.
4. **Department Admin** reviews under **Resolution Approvals** and clicks **Approve**.
5. **Citizen** receives a notification and submits **Feedback** (or disputes to reopen).
