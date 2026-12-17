import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_search_complaints_by_reference_or_title(auth_client, super_admin, complaint):
    client = auth_client(super_admin)
    res = client.get(reverse("complaints-list"), {"search": complaint.reference_number})
    assert res.status_code == 200
    assert res.data["count"] == 1
    assert res.data["results"][0]["id"] == complaint.id
