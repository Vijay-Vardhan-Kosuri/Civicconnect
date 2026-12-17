import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_cross_role_security_boundaries(
    auth_client,
    citizen,
    other_citizen,
    field_officer,
    other_officer,
    dept_admin,
    other_dept_admin,
    municipal_admin,
    complaint,
):
    assert auth_client(other_citizen).get(reverse("complaints-detail", args=[complaint.id])).status_code == 404
    assert auth_client(other_officer).get(reverse("complaints-detail", args=[complaint.id])).status_code == 404
    assert auth_client(other_dept_admin).get(reverse("complaints-detail", args=[complaint.id])).status_code == 404
    assert auth_client(municipal_admin).get(reverse("audit-logs-list")).status_code == 403
    assert auth_client(municipal_admin).get(reverse("roles-list")).status_code == 403
