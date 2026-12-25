import json
from pathlib import Path
from typing import Any

from app.parsers.base import (
    DocumentParser,
    ExtractedContent,
    ExtractionResult
)


class JSONParser(DocumentParser):
    """Extract structured content from JSON documents."""

    def parse(self, file_path: str | Path) -> ExtractionResult:
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"JSON file not found: {path}")

        if path.suffix.lower() != ".json":
            raise ValueError("The provided file is not a JSON document.")

        try:
            with path.open("r", encoding="utf-8-sig") as file:
                data: Any = json.load(file)

            extracted_text = json.dumps(
                data,
                ensure_ascii=False,
                indent=2,
            )

            content = []

            if extracted_text:
                content.append(
                    ExtractedContent(
                        section_number=1,
                        text=extracted_text,
                        section_type="document",
                    )
                )

            if isinstance(data, dict):
                root_type = "object"
                item_count = len(data)

            elif isinstance(data, list):
                root_type = "array"
                item_count = len(data)

            else:
                root_type = "scalar"
                item_count = 1

            return ExtractionResult(
                filename=path.name,
                file_type="json",
                total_sections=len(content),
                content=content,
                metadata={
                    "root_type": root_type,
                    "item_count": item_count,
                    "character_count": len(extracted_text),
                },
            )

        except UnicodeDecodeError as exc:
            raise ValueError(
                f"Unable to decode JSON file as UTF-8: {path.name}"
            ) from exc

        except json.JSONDecodeError as exc:
            raise ValueError(
                f"Invalid JSON document: {path.name}"
            ) from exc

        except OSError as exc:
            raise ValueError(
                f"Unable to read JSON file: {path.name}"
            ) from exc
