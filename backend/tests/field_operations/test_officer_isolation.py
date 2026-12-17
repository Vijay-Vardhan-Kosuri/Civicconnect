import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_field_officer_cannot_update_unassigned_complaint(
    auth_client, other_officer, complaint
):
    client = auth_client(other_officer)
    res = client.post(
        reverse("field-progress", args=[complaint.id]),
        {"activity_type": "SITE_VISIT", "notes": "Unauthorized visit"},
        format="json",
    )
    assert res.status_code == 403
