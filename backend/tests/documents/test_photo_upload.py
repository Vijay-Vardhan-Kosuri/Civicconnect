import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse


@pytest.mark.django_db
def test_citizen_can_upload_photo_to_own_complaint(auth_client, citizen, complaint, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    img = SimpleUploadedFile("pothole.jpg", b"\xff\xd8\xff\xe0test-jpeg", content_type="image/jpeg")
    client = auth_client(citizen)
    res = client.post(
        reverse("documents-list"),
        {"complaint": complaint.id, "attachment_type": "COMPLAINT_PHOTO", "file": img},
        format="multipart",
    )
    assert res.status_code == 201
    assert res.data["original_filename"] == "pothole.jpg"
