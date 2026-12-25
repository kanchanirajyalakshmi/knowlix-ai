
from app.parsers.base import DocumentParser
from app.parsers.csv_parser import CSVParser
from app.parsers.docx_parser import DOCXParser
from app.parsers.html_parser import HTMLParser
from app.parsers.json_parser import JSONParser
from app.parsers.legacy_office_parser import LegacyOfficeParser
from app.parsers.pdf_parser import PDFParser
from app.parsers.pptx_parser import PPTXParser
from app.parsers.text_parser import TextParser
from app.parsers.xls_parser import XLSParser
from app.parsers.xlsx_parser import XLSXParser


class ParserRegistry:
    """Select the appropriate parser based on file extension."""

    def __init__(self) -> None:
        self._parsers: dict[str, DocumentParser] = {
            ".pdf": PDFParser(),
            ".doc": LegacyOfficeParser(),
            ".docx": DOCXParser(),
            ".ppt": LegacyOfficeParser(),
            ".pptx": PPTXParser(),
            ".xlsx": XLSXParser(),
            ".xls": XLSParser(),
            ".txt": TextParser(),
            ".md": TextParser(),
            ".csv": CSVParser(),
            ".html": HTMLParser(),
            ".htm": HTMLParser(),
            ".json": JSONParser(),
        }

    def get_parser(self, file_extension: str) -> DocumentParser:
        """Return the parser registered for the given extension."""

        extension = file_extension.lower()

        if not extension.startswith("."):
            extension = f".{extension}"

        parser = self._parsers.get(extension)

        if parser is None:
            raise ValueError(
                f"Unsupported file format: {extension}"
            )

        return parser

    def supported_extensions(self) -> list[str]:
        """Return all supported parser extensions."""

        return sorted(self._parsers.keys())
