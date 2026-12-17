import pytest
from django.urls import reverse
from apps.complaints.models import Complaint, ComplaintStatus


@pytest.mark.django_db
def test_citizen_can_submit_complaint_with_auto_department(
    auth_client, citizen, category, municipality, ward, department
):
    client = auth_client(citizen)
    res = client.post(
        reverse("complaints-list"),
        {
            "title": "Broken sidewalk near school",
            "description": "Sidewalk slabs are broken and dangerous for children.",
            "category": category.id,
            "municipality": municipality.id,
            "ward": ward.id,
            "exact_location": "Outside St. Xavier School",
            "address": "School Road, Ward 1",
            "priority": "HIGH",
        },
        format="json",
    )
    assert res.status_code == 201
    assert res.data["reference_number"].startswith("CC-")
    c = Complaint.objects.get(id=res.data["id"])
    assert c.department_id == department.id
    assert c.status == ComplaintStatus.SUBMITTED
    assert c.expected_resolution_at is not None
