import pytest
from django.urls import reverse
from apps.complaints.models import ComplaintStatus


@pytest.mark.django_db
def test_citizen_submits_feedback_and_closes_complaint(auth_client, citizen, complaint):
    complaint.status = ComplaintStatus.RESOLVED
    complaint.save(update_fields=["status"])

    client = auth_client(citizen)
    res = client.post(
        reverse("feedback-list"),
        {
            "complaint": complaint.id,
            "resolution_rating": 5,
            "satisfaction_rating": 5,
            "officer_professionalism_rating": 5,
            "resolution_quality": "EXCELLENT",
            "comments": "Fast and clean repair.",
        },
        format="json",
    )
    assert res.status_code == 201
    complaint.refresh_from_db()
    assert complaint.status == ComplaintStatus.CLOSED
