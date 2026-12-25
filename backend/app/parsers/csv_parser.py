import csv
from pathlib import Path

from app.parsers.base import (
    DocumentParser,
    ExtractedContent,
    ExtractionResult
)


class CSVParser(DocumentParser):
    """Extract tabular data from CSV documents."""

    def parse(self, file_path: str | Path) -> ExtractionResult:
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"CSV file not found: {path}")

        if path.suffix.lower() != ".csv":
            raise ValueError("The provided file is not a CSV document.")

        content: list[ExtractedContent] = []

        try:
            with path.open(
                mode="r",
                encoding="utf-8-sig",
                newline="",
            ) as file:
                reader = csv.reader(file)

                rows = []
                column_count = 0

                for row in reader:
                    if not any(value.strip() for value in row):
                        continue

                    column_count = max(column_count, len(row))

                    rows.append(
                        " | ".join(value.strip() for value in row)
                    )

            csv_text = "\n".join(rows)

            if csv_text:
                content.append(
                    ExtractedContent(
                        section_number=1,
                        text=csv_text,
                        section_type="table",
                    )
                )

            return ExtractionResult(
                filename=path.name,
                file_type="csv",
                total_sections=len(content),
                content=content,
                metadata={
                    "row_count": len(rows),
                    "column_count": column_count,
                },
            )

        except UnicodeDecodeError as exc:
            raise ValueError(
                f"Unable to decode CSV file as UTF-8: {path.name}"
            ) from exc

        except OSError as exc:
            raise ValueError(
                f"Unable to read CSV file: {path.name}"
            ) from exc

        except csv.Error as exc:
            raise ValueError(
                f"Unable to parse CSV file: {path.name}"
            ) from exc
