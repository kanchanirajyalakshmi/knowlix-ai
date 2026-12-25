
from pathlib import Path

import pymupdf

from app.parsers.base import (
    DocumentParser,
    ExtractedContent,
    ExtractionResult,
)


class PDFParser(DocumentParser):
    """Extract text and metadata from PDF documents."""

    def parse(self, file_path: str | Path) -> ExtractionResult:
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"PDF file not found: {path}")

        if path.suffix.lower() != ".pdf":
            raise ValueError("The provided file is not a PDF.")

        content: list[ExtractedContent] = []

        try:
            with pymupdf.open(path) as document:
                if document.is_encrypted:
                    raise ValueError("Encrypted PDF files are not supported.")

                metadata = document.metadata or {}

                for page_number, page in enumerate(document, start=1):
                    extracted_text = page.get_text("text").strip()

                    content.append(
                        ExtractedContent(
                            section_number=page_number,
                            text=extracted_text,
                            section_type="page",
                        )
                    )

                return ExtractionResult(
                    filename=path.name,
                    file_type="pdf",
                    total_sections=len(content),
                    content=content,
                    metadata={
                        "title": metadata.get("title"),
                        "author": metadata.get("author"),
                        "subject": metadata.get("subject"),
                        "page_count": len(document),
                    },
                )

        except (FileNotFoundError, ValueError):
            raise

        except Exception as exc:
            raise ValueError(
                f"Unable to parse PDF file: {path.name}"
            ) from exc
