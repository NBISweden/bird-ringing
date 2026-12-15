from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from licensing.models import (
    Actor,
    ActorDocument,
    ActorTypeChoices,
    SexChoices,
    LicenseDocument,
)


class ActorDocumentUploadDownloadTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_superuser(
            username="testuser",
            email="test@example.com",
            password="testpassword",
        )
        self.client.force_authenticate(user=self.user)

        self.actor = self.create_actor("Test Actor")
        self.other_actor = self.create_actor("Other Actor")
        self.url = reverse(
            "actor-document-upload",
            kwargs={"pk": self.actor.pk},
        )

    def create_actor(self, name):
        return Actor.objects.create(
            full_name=name,
            type=ActorTypeChoices.PERSON,
            sex=SexChoices.UNDISCLOSED,
            created_by=self.user,
            updated_by=self.user,
        )

    def create_document(self, actor, data=b"%PDF-1.4\nTest document\n"):
        return ActorDocument.objects.create(
            actor=actor,
            reference="test-document.pdf",
            data=data,
            created_by=self.user,
            updated_by=self.user,
        )

    def download_url(self, actor, document):
        return reverse(
            "actor-document-download",
            kwargs={"pk": actor.pk, "document_id": document.pk},
        )

    def test_upload_document_to_actor(self):
        file_content = b"%PDF-1.4\nTest document\n"
        uploaded_file = SimpleUploadedFile(
            "test-document.pdf", file_content, content_type="application/pdf"
        )
        response = self.client.post(
            self.url, {"file": uploaded_file}, format="multipart"
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        self.assertEqual(ActorDocument.objects.count(), 1)
        document = ActorDocument.objects.get()

        self.assertEqual(document.actor, self.actor)
        self.assertEqual(document.reference, "test-document.pdf")
        self.assertEqual(bytes(document.data), file_content)
        self.assertEqual(document.created_by, self.user)
        self.assertEqual(document.updated_by, self.user)
        self.assertTrue(self.actor.actor_documents.filter(pk=document.pk).exists())
        self.assertFalse(self.other_actor.actor_documents.exists())
        self.assertFalse(LicenseDocument.objects.exists())
        self.assertEqual(response.data["id"], document.pk)
        self.assertEqual(response.data["reference"], document.reference)

    def test_upload_accepts_supported_file_signatures(self):
        cases = [
            ("document.pdf", b"%PDF-1.4\nTest document\n", status.HTTP_201_CREATED),
            ("image.jpg", b"\xff\xd8\xff\xe0test", status.HTTP_201_CREATED),
            ("image.png", b"\x89PNG\r\n\x1a\ntest", status.HTTP_201_CREATED),
            ("invalid.pdf", b"plain text", status.HTTP_400_BAD_REQUEST),
        ]
        for filename, file_data, expected_status in cases:
            with self.subTest(filename=filename):
                uploaded_file = SimpleUploadedFile(
                    filename, file_data, content_type="application/octet-stream"
                )
                response = self.client.post(
                    self.url, {"file": uploaded_file}, format="multipart"
                )
                self.assertEqual(response.status_code, expected_status, response.data)
                self.assertEqual(
                    self.actor.actor_documents.filter(reference=filename).exists(),
                    expected_status == status.HTTP_201_CREATED,
                )
        self.assertEqual(ActorDocument.objects.count(), 3)

    def test_upload_without_file_returns_400(self):
        response = self.client.post(self.url, {}, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(ActorDocument.objects.exists())

    def test_upload_keeps_existing_document(self):
        existing = self.create_document(self.actor)
        uploaded_file = SimpleUploadedFile(
            "new-document.pdf", b"%PDF-1.4\nNew document\n", content_type="application/pdf"
        )
        response = self.client.post(
            self.url, {"file": uploaded_file}, format="multipart"
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        self.assertEqual(
            set(self.actor.actor_documents.values_list("pk", flat=True)),
            {existing.pk, response.data["id"]},
        )
        existing.refresh_from_db()
        self.assertEqual(bytes(existing.data), b"%PDF-1.4\nTest document\n")

    def test_uploaded_document_remains_after_actor_update(self):
        uploaded_file = SimpleUploadedFile(
            "test-document.pdf", b"%PDF-1.4\nTest document\n", content_type="application/pdf"
        )
        response = self.client.post(
            self.url, {"file": uploaded_file}, format="multipart"
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        document_id = response.data["id"]
        response = self.client.patch(
            reverse("actor-detail", kwargs={"pk": self.actor.pk}),
            {"description": "Updated description"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK, response.data)
        self.actor.refresh_from_db()
        self.assertEqual(self.actor.description, "Updated description")
        self.assertTrue(self.actor.actor_documents.filter(pk=document_id).exists())

    def test_uploaded_document_is_in_actor_detail(self):
        uploaded_file = SimpleUploadedFile(
            "test-document.pdf", b"%PDF-1.4\nTest document\n", content_type="application/pdf"
        )
        response = self.client.post(
            self.url, {"file": uploaded_file}, format="multipart"
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        document_id = response.data["id"]
        response = self.client.get(reverse("actor-detail", kwargs={"pk": self.actor.pk}))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        documents = response.data["actor_documents"]
        self.assertEqual(len(documents), 1)
        self.assertEqual(documents[0]["id"], document_id)
        self.assertEqual(documents[0]["reference"], "test-document.pdf")
        self.assertNotIn("data", documents[0])

    def test_download_serves_pdf(self):
        file_data = b"%PDF-1.4\nTest document\n"
        document = self.create_document(self.actor, data=file_data)
        response = self.client.get(self.download_url(self.actor, document))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertEqual(response["Content-Disposition"], 'inline; filename="test-document.pdf"')
        self.assertEqual(b"".join(response.streaming_content), file_data)

    def test_download_returns_404_for_document_belonging_to_other_actor(self):
        document = self.create_document(self.other_actor)
        response = self.client.get(self.download_url(self.actor, document))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_download_returns_409_when_file_data_is_missing(self):
        document = self.create_document(self.actor, data=None)
        response = self.client.get(self.download_url(self.actor, document))
        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
