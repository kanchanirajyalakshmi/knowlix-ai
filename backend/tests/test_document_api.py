
from io import BytesIO

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.api.deps import get_db
from app.core.database import SessionLocal
from app.core.storage import STORAGE_DIR
from app.main import app
from app.models import Document


client = TestClient(app)


def override_get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


def test_document_upload_api():

    print("\nTEST: Document upload API integration")

    pdf_content = b"%PDF-1.4\nSample PDF content"

    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "integration_test.pdf",
                BytesIO(pdf_content),
                "application/pdf",
            )
        },
    )

    assert response.status_code == 201

    response_data = response.json()

    assert response_data["message"] == (
        "Document uploaded successfully"
    )

    document_data = response_data["document"]

    assert document_data["original_filename"] == (
        "integration_test.pdf"
    )

    assert document_data["file_type"] == "pdf"
    assert document_data["file_size"] == len(pdf_content)
    assert document_data["status"] == "uploaded"

    print("PASS: HTTP upload request successful")
    print("PASS: Pydantic response validation successful")

    # Verify database record.
    db = SessionLocal()

    try:
        document = db.scalar(
            select(Document).where(
                Document.id == document_data["id"]
            )
        )

        assert document is not None

        print("PASS: Database record created")

        # Verify physical file.
        saved_file = STORAGE_DIR / document.stored_filename

        assert saved_file.exists()
        assert saved_file.read_bytes() == pdf_content

        print("PASS: Physical file saved correctly")

        # Clean up test record and file.
        db.delete(document)
        db.commit()

        saved_file.unlink(missing_ok=True)

        print("PASS: Test data cleaned up")

    finally:
        db.close()


if __name__ == "__main__":
    try:
        test_document_upload_api()
        print("\nAll document API integration tests passed!")

    finally:
        app.dependency_overrides.clear()

