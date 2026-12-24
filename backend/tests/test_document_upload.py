
import asyncio
from io import BytesIO
from pathlib import Path

from fastapi import HTTPException, UploadFile

from app.core.storage import STORAGE_DIR
from app.services.document_upload import save_uploaded_file


async def run_tests():

    # TEST 1: Valid PDF
    print("\nTEST 1: Valid PDF upload")

    pdf_content = b"%PDF-1.4\nSample PDF content"

    pdf_file = UploadFile(
        filename="sample.pdf",
        file=BytesIO(pdf_content),
    )

    result = await save_uploaded_file(pdf_file)

    saved_path = Path(result["file_path"])

    assert saved_path.exists()
    assert result["file_type"] == "pdf"
    assert result["file_size"] == len(pdf_content)

    print("PASS: PDF uploaded successfully")
    print("Stored filename:", result["stored_filename"])

    saved_path.unlink()

    # TEST 2: Unsupported format
    print("\nTEST 2: Unsupported format")

    invalid_file = UploadFile(
        filename="sample.exe",
        file=BytesIO(b"executable content"),
    )

    try:
        await save_uploaded_file(invalid_file)
        raise AssertionError("Unsupported file was accepted")
    except HTTPException as exc:
        assert exc.status_code == 400
        print("PASS:", exc.detail)

    # TEST 3: Empty file
    print("\nTEST 3: Empty file")

    empty_file = UploadFile(
        filename="empty.pdf",
        file=BytesIO(b""),
    )

    try:
        await save_uploaded_file(empty_file)
        raise AssertionError("Empty file was accepted")
    except HTTPException as exc:
        assert exc.status_code == 400
        print("PASS:", exc.detail)

    # TEST 4: File exceeding 100 MB
    print("\nTEST 4: Oversized file")

    oversized_file = UploadFile(
        filename="large.pdf",
        file=BytesIO(
            b"x" * (101 * 1024 * 1024)
        ),
    )

    try:
        await save_uploaded_file(oversized_file)
        raise AssertionError("Oversized file was accepted")
    except HTTPException as exc:
        assert exc.status_code == 413
        print("PASS:", exc.detail)

    print("\nAll upload service tests completed!")
        # TEST 5: Invalid PDF content
    print("\nTEST 5: Invalid PDF content")

    files_before = set(STORAGE_DIR.iterdir())

    fake_pdf = UploadFile(
        filename="fake.pdf",
        file=BytesIO(b"This is not a real PDF document"),
    )

    try:
        await save_uploaded_file(fake_pdf)
        raise AssertionError("Invalid PDF was accepted")

    except HTTPException as exc:
        assert exc.status_code == 400
        print("PASS:", exc.detail)

    files_after = set(STORAGE_DIR.iterdir())

    assert files_after == files_before

    print("PASS: Invalid PDF removed from storage")
if __name__ == "__main__":
    asyncio.run(run_tests())

