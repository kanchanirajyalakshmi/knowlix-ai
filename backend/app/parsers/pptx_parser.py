
from pathlib import Path

from pptx import Presentation

from app.parsers.base import (
    DocumentParser,
    ExtractedContent,
    ExtractionResult
)


class PPTXParser(DocumentParser):
    """Extract text and tables from PowerPoint presentations."""

    def parse(self, file_path: str | Path) -> ExtractionResult:
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"PPTX file not found: {path}")

        if path.suffix.lower() != ".pptx":
            raise ValueError("The provided file is not a PPTX document.")

        content: list[ExtractedContent] = []

        try:
            presentation = Presentation(str(path))

            for slide_number, slide in enumerate(
                presentation.slides,
                start=1,
            ):
                slide_content = []

                for shape in slide.shapes:

                    # Extract normal text
                    if shape.has_text_frame:
                        text = shape.text.strip()

                        if text:
                            slide_content.append(text)

                    # Extract table content
                    if shape.has_table:
                        table = shape.table

                        for row in table.rows:
                            cells = [
                                cell.text.strip().replace("\n", " ")
                                for cell in row.cells
                            ]

                            slide_content.append(
                                " | ".join(cells)
                            )

                combined_text = "\n".join(slide_content).strip()

                content.append(
                    ExtractedContent(
                        section_number=slide_number,
                        text=combined_text,
                        section_type="slide",
                    )
                )

            properties = presentation.core_properties

            return ExtractionResult(
                filename=path.name,
                file_type="pptx",
                total_sections=len(content),
                content=content,
                metadata={
                    "title": properties.title,
                    "author": properties.author,
                    "subject": properties.subject,
                    "slide_count": len(presentation.slides),
                },
            )

        except Exception as exc:
            raise ValueError(
                f"Unable to parse PPTX file: {path.name}"
            ) from exc
