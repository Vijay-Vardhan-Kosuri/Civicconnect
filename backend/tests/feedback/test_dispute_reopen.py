import pytest
from django.urls import reverse
from apps.complaints.models import ComplaintStatus


@pytest.mark.django_db
def test_disputed_feedback_reopens_complaint(auth_client, citizen, complaint):
    complaint.status = ComplaintStatus.RESOLVED
    complaint.save(update_fields=["status"])
    client = auth_client(citizen)
    res = client.post(
        reverse("feedback-list"),
        {
            "complaint": complaint.id,
            "resolution_rating": 1,
            "satisfaction_rating": 1,
            "resolution_quality": "POOR",
            "is_disputed": True,
            "dispute_reason": "Pothole was only covered with loose gravel.",
        },
        format="json",
    )
    assert res.status_code == 201
    complaint.refresh_from_db()
    assert complaint.status == ComplaintStatus.REOPENED
