
from pathlib import Path
from tempfile import TemporaryDirectory

from app.parsers.base import DocumentParser, ExtractionResult
from app.parsers.docx_parser import DOCXParser
from app.parsers.pptx_parser import PPTXParser
from app.services.office_converter import convert_office_document


class LegacyOfficeParser(DocumentParser):
    """Parse legacy DOC and PPT documents using LibreOffice conversion."""

    def parse(self, file_path: str | Path) -> ExtractionResult:
        path = Path(file_path)

        if not path.is_file():
            raise FileNotFoundError(
                f"Office document not found: {path}"
            )

        extension = path.suffix.lower()

        if extension not in {".doc", ".ppt"}:
            raise ValueError(
                f"Unsupported legacy Office format: {extension}"
            )

        if extension == ".doc":
            parser = DOCXParser()
        else:
            parser = PPTXParser()

        try:
            with TemporaryDirectory(
                prefix="knowlix_legacy_"
            ) as temporary_directory:

                converted_file = convert_office_document(
                    file_path=path,
                    output_directory=temporary_directory,
                )

                result = parser.parse(converted_file)

                # Preserve the original document identity.
                result.filename = path.name
                result.file_type = extension.lstrip(".")

                result.metadata["converted_from"] = extension

                return result

        except Exception as exc:
            raise ValueError(
                f"Unable to parse legacy Office document: {path.name}"
            ) from exc
