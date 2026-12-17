from datetime import timedelta
import pytest
from django.urls import reverse
from django.utils import timezone
from apps.complaints.models import ComplaintPriority, ComplaintStatus
from apps.escalation.models import SLAPolicy


@pytest.mark.django_db
def test_sla_policy_applied_on_complaint_creation_and_escalated_when_overdue(
    auth_client, super_admin, citizen, category, municipality, ward
):
    SLAPolicy.objects.create(
        name="Critical Road SLA",
        category=category,
        priority=ComplaintPriority.CRITICAL,
        target_hours=12,
    )
    c_res = auth_client(citizen).post(
        reverse("complaints-list"),
        {
            "title": "Bridge railing collapsed",
            "description": "Pedestrian railing on main bridge collapsed.",
            "category": category.id,
            "municipality": municipality.id,
            "ward": ward.id,
            "exact_location": "River Bridge",
            "address": "Bridge Road",
            "priority": ComplaintPriority.CRITICAL,
        },
        format="json",
    )
    assert c_res.status_code == 201
    from apps.complaints.models import Complaint

    comp = Complaint.objects.get(id=c_res.data["id"])
    comp.expected_resolution_at = timezone.now() - timedelta(hours=2)
    comp.save(update_fields=["expected_resolution_at"])

    check_res = auth_client(super_admin).post(reverse("run-sla-check"))
    assert check_res.status_code == 200
    assert check_res.data["escalated_count"] == 1
    comp.refresh_from_db()
    assert comp.status == ComplaintStatus.ESCALATED
