
import asyncio
from io import BytesIO
from unittest.mock import patch

from fastapi import UploadFile
from sqlalchemy.exc import SQLAlchemyError

from app.api.documents import upload_document
from app.core.storage import STORAGE_DIR


async def test_database_failure_cleanup():

    print("\nTEST: Database failure cleanup")

    files_before = set(STORAGE_DIR.iterdir())

    upload = UploadFile(
        filename="failure_test.pdf",
        file=BytesIO(b"%PDF-1.4\nSample PDF content"),
    )

    try:
        with patch(
            "app.api.documents.Session",
            create=True,
        ):
            pass

        # Use a mock database session.
        from unittest.mock import MagicMock

        db = MagicMock()

        db.commit.side_effect = SQLAlchemyError(
            "Simulated database failure"
        )

        try:
            await upload_document(
                file=upload,
                db=db,
            )

            raise AssertionError(
                "Database failure was not handled"
            )

        except Exception as exc:
            from fastapi import HTTPException

            assert isinstance(exc, HTTPException)
            assert exc.status_code == 500

            print("PASS: Database failure handled")

        db.rollback.assert_called_once()

        files_after = set(STORAGE_DIR.iterdir())

        assert files_after == files_before

        print("PASS: Uploaded file removed after failure")
        print("PASS: Database rollback executed")

    finally:
        await upload.close()


if __name__ == "__main__":
    asyncio.run(test_database_failure_cleanup())

