
import re
import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile

from app.core.config import settings
from app.core.storage import STORAGE_DIR
from app.services.document_validation import validate_document_content


CHUNK_SIZE = 1024 * 1024  # 1 MB


def sanitize_filename(filename: str) -> str:
    """Sanitize a client-provided filename."""

    safe_name = Path(filename.replace("\\", "/")).name

    file_path = Path(safe_name)
    name = file_path.stem
    extension = file_path.suffix.lower()

    name = re.sub(r"[^a-zA-Z0-9_-]", "_", name)
    name = re.sub(r"_+", "_", name)
    name = name.strip("_")

    if not name:
        name = "uploaded_file"

    return f"{name}{extension}"


async def save_uploaded_file(file: UploadFile) -> dict:

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required",
        )

    original_filename = sanitize_filename(file.filename)
    file_extension = Path(original_filename).suffix.lower()

    if file_extension not in settings.ALLOWED_FILE_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file format",
        )

    stored_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = STORAGE_DIR / stored_filename

    max_size = settings.MAX_FILE_SIZE_MB * 1024 * 1024
    total_size = 0

    try:
        # Save the uploaded file in chunks.
        with file_path.open("wb") as destination:

            while chunk := await file.read(CHUNK_SIZE):

                total_size += len(chunk)

                if total_size > max_size:
                    raise HTTPException(
                        status_code=413,
                        detail=(
                            f"File exceeds the maximum "
                            f"size of {settings.MAX_FILE_SIZE_MB} MB"
                        ),
                    )

                destination.write(chunk)

        # Reject empty files.
        if total_size == 0:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty",
            )

        # Validate the actual file content.
        try:
            validate_document_content(
                file_path=file_path,
                file_extension=file_extension,
            )

        except ValueError as exc:
            raise HTTPException(
                status_code=400,
                detail=str(exc),
            ) from exc

        return {
            "original_filename": original_filename,
            "stored_filename": stored_filename,
            "file_path": str(file_path),
            "file_type": file_extension.lstrip("."),
            "file_size": total_size,
        }

    except Exception:
        # Remove the partially saved or invalid file.
        file_path.unlink(missing_ok=True)
        raise

    finally:
        await file.close()
