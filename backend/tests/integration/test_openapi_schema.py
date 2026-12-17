import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_swagger_openapi_schema_accessible(api_client):
    res = api_client.get(reverse("schema"))
    assert res.status_code == 200
