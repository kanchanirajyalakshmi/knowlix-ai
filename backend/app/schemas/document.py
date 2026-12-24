
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DocumentResponse(BaseModel):
    """Schema for document information returned by the API."""

    id: str
    original_filename: str
    stored_filename: str
    file_type: str
    file_size: int = Field(ge=1)
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentUploadResponse(BaseModel):
    """Schema for successful document upload response."""

    message: str
    document: DocumentResponse

