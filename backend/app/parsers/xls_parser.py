
from pathlib import Path

import xlrd

from app.parsers.base import (
    DocumentParser,
    ExtractedContent,
    ExtractionResult
)


class XLSParser(DocumentParser):
    """Extract worksheet data from legacy XLS workbooks."""

    def parse(self, file_path: str | Path) -> ExtractionResult:
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"XLS file not found: {path}")

        if path.suffix.lower() != ".xls":
            raise ValueError("The provided file is not an XLS document.")

        content: list[ExtractedContent] = []
        workbook = None

        try:
            workbook = xlrd.open_workbook(
                filename=str(path),
                on_demand=True,
            )

            for sheet_number, worksheet in enumerate(
                workbook.sheets(),
                start=1,
            ):
                rows = []

                for row_number in range(worksheet.nrows):
                    values = worksheet.row_values(row_number)

                    formatted_values = [
                        str(int(value))
                        if isinstance(value, float) and value.is_integer()
                        else str(value) if value != "" else ""
                        for value in values
                    ]
                    if any(value.strip() for value in formatted_values):
                        rows.append(" | ".join(formatted_values))

                sheet_text = "\n".join(rows)

                if sheet_text:
                    sheet_text = f"Worksheet: {worksheet.name}\n{sheet_text}"
                else:
                    sheet_text = f"Worksheet: {worksheet.name}"

                content.append(
                    ExtractedContent(
                        section_number=sheet_number,
                        text=sheet_text,
                        section_type="sheet",
                    )
                )

            return ExtractionResult(
                filename=path.name,
                file_type="xls",
                total_sections=len(content),
                content=content,
                metadata={
                    "sheet_names": workbook.sheet_names(),
                    "sheet_count": workbook.nsheets,
                },
            )

        except Exception as exc:
            raise ValueError(
                f"Unable to parse XLS file: {path.name}"
            ) from exc

        finally:
            if workbook is not None:
                workbook.release_resources()
