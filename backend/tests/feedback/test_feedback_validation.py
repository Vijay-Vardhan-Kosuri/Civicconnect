import pytest
from django.urls import reverse
from apps.complaints.models import ComplaintStatus
from apps.feedback.models import Feedback


@pytest.mark.django_db
def test_duplicate_feedback_or_unresolved_complaint_rejected(auth_client, citizen, complaint):
    client = auth_client(citizen)
    res_early = client.post(
        reverse("feedback-list"),
        {
            "complaint": complaint.id,
            "resolution_rating": 4,
            "satisfaction_rating": 4,
            "resolution_quality": "GOOD",
        },
        format="json",
    )
    assert res_early.status_code == 400

    complaint.status = ComplaintStatus.RESOLVED
    complaint.save(update_fields=["status"])
    Feedback.objects.create(
        complaint=complaint, citizen=citizen, resolution_rating=5, satisfaction_rating=5
    )
    res_dup = client.post(
        reverse("feedback-list"),
        {
            "complaint": complaint.id,
            "resolution_rating": 5,
            "satisfaction_rating": 5,
            "resolution_quality": "EXCELLENT",
        },
        format="json",
    )
    assert res_dup.status_code == 400
