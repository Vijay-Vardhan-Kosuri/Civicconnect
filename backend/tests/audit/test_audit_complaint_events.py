import pytest
from django.urls import reverse
from apps.audit.models import AuditLog


@pytest.mark.django_db
def test_complaint_verify_creates_status_transition_audit_log(
    auth_client, dept_admin, complaint
):
    client = auth_client(dept_admin)
    client.post(reverse("complaints-verify", args=[complaint.id]), {}, format="json")
    assert AuditLog.objects.filter(
        action="STATUS_TRANSITION", entity_type="Complaint", entity_id=str(complaint.id)
    ).exists()
