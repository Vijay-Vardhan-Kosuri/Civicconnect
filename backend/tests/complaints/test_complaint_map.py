import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_map_markers_omit_private_citizen_address(auth_client, dept_admin, complaint):
    client = auth_client(dept_admin)
    res = client.get(reverse("complaints-map-markers"))
    assert res.status_code == 200
    assert len(res.data) == 1
    marker = res.data[0]
    assert "latitude" in marker
    assert "longitude" in marker
    assert "address" not in marker
