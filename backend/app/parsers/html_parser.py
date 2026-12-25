from pathlib import Path

from bs4 import BeautifulSoup

from app.parsers.base import (
    DocumentParser,
    ExtractedContent,
    ExtractionResult
)


class HTMLParser(DocumentParser):
    """Extract meaningful text and metadata from HTML documents."""

    def parse(self, file_path: str | Path) -> ExtractionResult:
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"HTML file not found: {path}")

        if path.suffix.lower() not in {".html", ".htm"}:
            raise ValueError("The provided file is not an HTML document.")

        try:
            html_content = path.read_text(encoding="utf-8-sig")

            soup = BeautifulSoup(html_content, "html.parser")

            # Extract document title
            title = (
                soup.title.get_text(strip=True)
                if soup.title
                else None
            )

            # Remove non-content elements
            for element in soup(
                ["script", "style", "noscript", "svg"]
            ):
                element.decompose()

            # Extract meaningful text
            extracted_text = soup.get_text(
                separator="\n",
                strip=True,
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

            return ExtractionResult(
                filename=path.name,
                file_type="html",
                total_sections=len(content),
                content=content,
                metadata={
                    "title": title,
                    "character_count": len(extracted_text),
                },
            )

        except UnicodeDecodeError as exc:
            raise ValueError(
                f"Unable to decode HTML file as UTF-8: {path.name}"
            ) from exc

        except OSError as exc:
            raise ValueError(
                f"Unable to read HTML file: {path.name}"
            ) from exc

        except Exception as exc:
            raise ValueError(
                f"Unable to parse HTML file: {path.name}"
            ) from exc
