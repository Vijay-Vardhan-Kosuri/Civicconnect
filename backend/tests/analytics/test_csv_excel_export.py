import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_export_csv_and_excel_reports(auth_client, super_admin, complaint):
    client = auth_client(super_admin)
    csv_res = client.get(reverse("analytics-export"), {"format": "csv"})
    assert csv_res.status_code == 200
    assert "text/csv" in csv_res["Content-Type"]
    assert complaint.reference_number.encode() in csv_res.content

    xlsx_res = client.get(reverse("analytics-export"), {"format": "excel"})
    assert xlsx_res.status_code == 200
    assert "spreadsheetml" in xlsx_res["Content-Type"]
