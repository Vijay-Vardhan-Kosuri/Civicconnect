import pytest
from django.urls import reverse
from apps.escalation.services import escalate_complaint


@pytest.mark.django_db
def test_admin_can_acknowledge_escalation_event(auth_client, dept_admin, complaint):
    event = escalate_complaint(complaint, reason="Delayed beyond SLA")
    client = auth_client(dept_admin)
    res = client.post(reverse("escalation-events-acknowledge", args=[event.id]))
    assert res.status_code == 200
    assert res.data["acknowledged"] is True
