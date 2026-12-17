import pytest
from django.urls import reverse
from django.utils import timezone
from apps.complaints.models import ComplaintStatus
from apps.notifications.models import Notification


@pytest.mark.django_db
def test_full_grievance_lifecycle_from_registration_to_analytics(
    api_client,
    auth_client,
    roles,
    municipality,
    ward,
    department,
    category,
    dept_admin,
    field_officer,
    super_admin,
):
    # 1. Citizen registers & logs in
    reg_res = api_client.post(
        reverse("auth-register"),
        {
            "full_name": "E2E Citizen",
            "email": "e2ecitizen@example.com",
            "phone_number": "+919988776655",
            "password": "E2EPassword@2026",
            "confirm_password": "E2EPassword@2026",
            "address": "101 Civic Street",
            "municipality": municipality.id,
            "ward": ward.id,
        },
        format="json",
    )
    assert reg_res.status_code == 201
    token = reg_res.data["tokens"]["access"]
    citizen_client = api_client
    citizen_client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    # 2. Citizen submits complaint
    comp_res = citizen_client.post(
        reverse("complaints-list"),
        {
            "title": "Severe road cave-in near Market",
            "description": "Road surface collapsed after heavy rain.",
            "category": category.id,
            "municipality": municipality.id,
            "ward": ward.id,
            "exact_location": "Market Gate 1",
            "address": "Market Road",
            "priority": "CRITICAL",
        },
        format="json",
    )
    assert comp_res.status_code == 201
    cid = comp_res.data["id"]

    # 3. Dept admin verifies complaint
    da_client = auth_client(dept_admin)
    assert da_client.post(reverse("complaints-verify", args=[cid]), {}, format="json").status_code == 200

    # 4. Dept admin assigns field officer
    assign_res = da_client.post(
        reverse("assignments-list"),
        {"complaint": cid, "department": department.id, "field_officer": field_officer.id},
        format="json",
    )
    assert assign_res.status_code == 201

    # 5. Field officer investigates & logs progress
    fo_client = auth_client(field_officer)
    assert (
        fo_client.post(
            reverse("field-progress", args=[cid]),
            {"activity_type": "SITE_VISIT", "notes": "Inspected sinkhole."},
            format="json",
        ).status_code
        == 201
    )

    # 6. Field officer submits resolution
    res_sub = fo_client.post(
        reverse("field-resolution", args=[cid]),
        {
            "resolution_description": "Filled and paved road.",
            "work_completed_at": timezone.now().isoformat(),
        },
        format="json",
    )
    assert res_sub.status_code == 201
    sub_id = res_sub.data["id"]

    # 7. Dept admin approves resolution
    assert (
        da_client.post(
            reverse("resolutions-approve", args=[sub_id]),
            {"comments": "Approved"},
            format="json",
        ).status_code
        == 200
    )

    # 8. Citizen received notification
    assert Notification.objects.filter(
        recipient_id=reg_res.data["user"]["id"], complaint_id=cid
    ).count() >= 2

    # 9. Citizen submits feedback -> Closed
    fb_res = citizen_client.post(
        reverse("feedback-list"),
        {
            "complaint": cid,
            "resolution_rating": 5,
            "satisfaction_rating": 5,
            "resolution_quality": "EXCELLENT",
            "comments": "Great job!",
        },
        format="json",
    )
    assert fb_res.status_code == 201

    # 10. Complaint reflected in analytics
    ov = auth_client(super_admin).get(reverse("analytics-overview")).data
    assert ov["total_complaints"] == 1
    assert ov["resolved_complaints"] == 1
    assert ov["resolution_rate"] == 100.0
