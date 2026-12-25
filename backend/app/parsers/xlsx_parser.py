
from pathlib import Path
from typing import Any

from openpyxl import load_workbook

from app.parsers.base import (
    DocumentParser,
    ExtractedContent,
    ExtractionResult
)


class XLSXParser(DocumentParser):
    """Extract worksheet data from XLSX workbooks."""

    def parse(self, file_path: str | Path) -> ExtractionResult:
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"XLSX file not found: {path}")

        if path.suffix.lower() != ".xlsx":
            raise ValueError("The provided file is not an XLSX document.")

        content: list[ExtractedContent] = []

        try:
            workbook = load_workbook(
                filename=path,
                read_only=True,
                data_only=True,
            )

            try:
                for sheet_number, worksheet in enumerate(
                    workbook.worksheets,
                    start=1,
                ):
                    rows = []

                    for row in worksheet.iter_rows(values_only=True):
                        values = [
                            str(value) if value is not None else ""
                            for value in row
                        ]

                        if any(value.strip() for value in values):
                            rows.append(" | ".join(values))

                    sheet_text = "\n".join(rows)

                    if sheet_text:
                        sheet_text = f"Worksheet: {worksheet.title}\n{sheet_text}"
                    else:
                        sheet_text = f"Worksheet: {worksheet.title}"

                    content.append(
                        ExtractedContent(
                            section_number=sheet_number,
                            text=sheet_text,
                            section_type="sheet",
                        )
                    )

                properties = workbook.properties

                metadata: dict[str, Any] = {
                    "title": properties.title,
                    "creator": properties.creator,
                    "subject": properties.subject,
                    "sheet_names": workbook.sheetnames,
                    "sheet_count": len(workbook.worksheets),
                }

                return ExtractionResult(
                    filename=path.name,
                    file_type="xlsx",
                    total_sections=len(content),
                    content=content,
                    metadata=metadata,
                )

            finally:
                workbook.close()

        except Exception as exc:
            raise ValueError(
                f"Unable to parse XLSX file: {path.name}"
            ) from exc
