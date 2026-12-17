import pytest
from django.urls import reverse
from apps.complaints.models import ComplaintStatus


@pytest.mark.django_db
def test_grievance_reviewer_records_reopen_recommendation(
    auth_client, reviewer, complaint
):
    complaint.status = ComplaintStatus.REJECTED
    complaint.save(update_fields=["status"])
    client = auth_client(reviewer)
    res = client.post(
        reverse("complaint-reviews-list"),
        {
            "complaint": complaint.id,
            "decision": "REOPEN_RECOMMENDED",
            "findings": "Rejection lacked photographic verification.",
            "recommended_action": "Assign fresh inspection.",
        },
        format="json",
    )
    assert res.status_code == 201
    complaint.refresh_from_db()
    assert complaint.status == ComplaintStatus.REOPENED
