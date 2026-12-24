
import logging
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models import Document
from app.schemas import DocumentUploadResponse
from app.services.document_upload import save_uploaded_file


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)


@router.post(
    "/upload",
    status_code=201,
    response_model=DocumentUploadResponse,
)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    # Save and validate the physical file.
    file_data = await save_uploaded_file(file)

    file_path = Path(file_data["file_path"])

    try:
        # Create database record.
        document = Document(
            original_filename=file_data["original_filename"],
            stored_filename=file_data["stored_filename"],
            file_path=file_data["file_path"],
            file_type=file_data["file_type"],
            file_size=file_data["file_size"],
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        return {
            "message": "Document uploaded successfully",
            "document": document,
        }

    except SQLAlchemyError as exc:
        db.rollback()

        logger.exception(
            "Database operation failed during document upload"
        )

        try:
            file_path.unlink(missing_ok=True)
        except OSError:
            logger.exception(
                "Failed to remove uploaded file after database failure"
            )

        raise HTTPException(
            status_code=500,
            detail="Failed to save document metadata",
        ) from exc
