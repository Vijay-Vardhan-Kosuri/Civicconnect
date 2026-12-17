import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_citizen_cannot_submit_grievance_review(auth_client, citizen, complaint):
    client = auth_client(citizen)
    res = client.post(
        reverse("complaint-reviews-list"),
        {"complaint": complaint.id, "decision": "UPHELD", "findings": "Self review"},
        format="json",
    )
    assert res.status_code == 403
