import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_export_pdf_report(auth_client, super_admin, complaint):
    client = auth_client(super_admin)
    pdf_res = client.get(reverse("analytics-export"), {"format": "pdf"})
    assert pdf_res.status_code == 200
    assert pdf_res["Content-Type"] == "application/pdf"
    assert pdf_res.content.startswith(b"%PDF")
