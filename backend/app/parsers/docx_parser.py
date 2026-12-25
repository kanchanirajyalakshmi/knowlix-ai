
from pathlib import Path

from docx import Document

from app.parsers.base import (
    DocumentParser,
    ExtractedContent,
    ExtractionResult
)


class DOCXParser(DocumentParser):
    """Extract paragraphs and tables from DOCX documents."""

    def parse(self, file_path: str | Path) -> ExtractionResult:
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"DOCX file not found: {path}")

        if path.suffix.lower() != ".docx":
            raise ValueError("The provided file is not a DOCX document.")

        content: list[ExtractedContent] = []

        try:
            document = Document(path)

            # Extract paragraphs
            for paragraph in document.paragraphs:
                text = paragraph.text.strip()

                if text:
                    content.append(
                        ExtractedContent(
                            section_number=len(content) + 1,
                            text=text,
                            section_type="paragraph",
                        )
                    )

            # Extract tables
            for table_number, table in enumerate(document.tables, start=1):
                rows = []

                for row in table.rows:
                    cells = [
                        cell.text.strip().replace("\n", " ")
                        for cell in row.cells
                    ]
                    rows.append(" | ".join(cells))

                table_text = "\n".join(rows).strip()

                if table_text:
                    content.append(
                        ExtractedContent(
                            section_number=len(content) + 1,
                            text=table_text,
                            section_type="table",
                        )
                    )

            properties = document.core_properties

            return ExtractionResult(
                filename=path.name,
                file_type="docx",
                total_sections=len(content),
                content=content,
                metadata={
                    "title": properties.title,
                    "author": properties.author,
                    "subject": properties.subject,
                    "paragraph_count": len(document.paragraphs),
                    "table_count": len(document.tables),
                },
            )

        except Exception as exc:
            raise ValueError(
                f"Unable to parse DOCX file: {path.name}"
            ) from exc
