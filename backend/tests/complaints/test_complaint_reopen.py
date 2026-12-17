import pytest
from django.urls import reverse
from apps.complaints.models import ComplaintStatus


@pytest.mark.django_db
def test_citizen_can_reopen_resolved_own_complaint(auth_client, citizen, complaint):
    complaint.status = ComplaintStatus.RESOLVED
    complaint.save(update_fields=["status"])
    client = auth_client(citizen)
    res = client.post(
        reverse("complaints-reopen", args=[complaint.id]),
        {"reason": "Issue recurred after rain."},
        format="json",
    )
    assert res.status_code == 200
    complaint.refresh_from_db()
    assert complaint.status == ComplaintStatus.REOPENED
    assert complaint.reopened_count == 1


@pytest.mark.django_db
def test_other_citizen_cannot_reopen_complaint(auth_client, other_citizen, complaint):
    complaint.status = ComplaintStatus.RESOLVED
    complaint.save(update_fields=["status"])
    client = auth_client(other_citizen)
    res = client.post(
        reverse("complaints-reopen", args=[complaint.id]),
        {"reason": "Unauthorized"},
        format="json",
    )
    assert res.status_code == 404
