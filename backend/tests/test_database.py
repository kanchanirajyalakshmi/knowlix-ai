from uuid import uuid4

from sqlalchemy import select

from app.core.database import SessionLocal
from app.models import Document


def test_document_crud():
    db = SessionLocal()
    document_id = str(uuid4())

    try:
        # CREATE
        document = Document(
            id=document_id,
            original_filename="sample.pdf",
            stored_filename=f"{document_id}.pdf",
            file_path=f"storage/uploads/{document_id}.pdf",
            file_type="pdf",
            file_size=1024,
        )

        db.add(document)
        db.commit()

        print("CREATE: Document inserted successfully")

        # READ
        result = db.scalar(
            select(Document).where(Document.id == document_id)
        )

        assert result is not None
        print("READ:", result.original_filename)
        print("STATUS:", result.status)

        # UPDATE
        result.original_filename = "updated_sample.pdf"
        db.commit()
        db.refresh(result)

        print("UPDATE:", result.original_filename)
	
        # DELETE
        db.delete(result)
        db.commit()

        print("DELETE: Document deleted successfully")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    test_document_crud()
