
from pathlib import Path

from app.parsers.base import (
    DocumentParser,
    ExtractedContent,
    ExtractionResult
)


class TextParser(DocumentParser):
    """Extract text from TXT and Markdown documents."""

    SUPPORTED_EXTENSIONS = {".txt", ".md"}

    def parse(self, file_path: str | Path) -> ExtractionResult:
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"Text file not found: {path}")

        extension = path.suffix.lower()

        if extension not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Unsupported text file extension: {extension}"
            )

        try:
            text = path.read_text(encoding="utf-8-sig").strip()

            content = []

            if text:
                content.append(
                    ExtractedContent(
                        section_number=1,
                        text=text,
                        section_type="document",
                    )
                )

            return ExtractionResult(
                filename=path.name,
                file_type=extension.lstrip("."),
                total_sections=len(content),
                content=content,
                metadata={
                    "character_count": len(text),
                    "line_count": len(text.splitlines()),
                },
            )

        except UnicodeDecodeError as exc:
            raise ValueError(
                f"Unable to decode text file as UTF-8: {path.name}"
            ) from exc

        except OSError as exc:
            raise ValueError(
                f"Unable to read text file: {path.name}"
            ) from exc
