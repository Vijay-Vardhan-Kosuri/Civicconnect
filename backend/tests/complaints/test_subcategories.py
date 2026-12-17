import pytest
from django.urls import reverse
from apps.complaints.models import ComplaintSubcategory


@pytest.mark.django_db
def test_subcategory_must_belong_to_selected_category(
    auth_client, citizen, category, municipality, ward, department
):
    from apps.complaints.models import ComplaintCategory

    other_cat = ComplaintCategory.objects.create(name="Water", code="WATER_TEST")
    wrong_sub = ComplaintSubcategory.objects.create(
        category=other_cat, name="Pipe Burst", code="PIPE_BURST"
    )
    client = auth_client(citizen)
    res = client.post(
        reverse("complaints-list"),
        {
            "title": "Road pothole",
            "description": "Deep pothole on main avenue.",
            "category": category.id,
            "subcategory": wrong_sub.id,
            "municipality": municipality.id,
            "ward": ward.id,
            "exact_location": "Main Ave",
            "address": "Main Ave",
        },
        format="json",
    )
    assert res.status_code == 400
