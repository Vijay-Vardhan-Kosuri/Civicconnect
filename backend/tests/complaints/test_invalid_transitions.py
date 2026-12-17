import pytest
from django.urls import reverse
from apps.complaints.models import ComplaintStatus


@pytest.mark.django_db
def test_invalid_status_transition_rejected(auth_client, dept_admin, complaint):
    client = auth_client(dept_admin)
    # Cannot jump directly from SUBMITTED to CLOSED
    res = client.post(
        reverse("complaints-transition", args=[complaint.id]),
        {"status": ComplaintStatus.CLOSED},
        format="json",
    )
    assert res.status_code == 400


@pytest.mark.django_db
def test_citizen_cannot_transition_status(auth_client, citizen, complaint):
    client = auth_client(citizen)
    res = client.post(
        reverse("complaints-transition", args=[complaint.id]),
        {"status": ComplaintStatus.VERIFIED},
        format="json",
    )
    assert res.status_code == 403
