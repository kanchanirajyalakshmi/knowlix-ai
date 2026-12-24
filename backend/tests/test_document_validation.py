
import io
import tempfile
import unittest
import zipfile

from pathlib import Path

from app.services.document_validation import validate_document_content


class TestDocumentValidation(unittest.TestCase):

    def validate_content(self, content: bytes, extension: str):
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / f"sample{extension}"
            file_path.write_bytes(content)

            return validate_document_content(file_path, extension)

    @staticmethod
    def create_office_archive(required_file: str) -> bytes:
        """Create a minimal ZIP structure for an Office document."""

        buffer = io.BytesIO()

        with zipfile.ZipFile(buffer, "w") as archive:
            archive.writestr(
                "[Content_Types].xml",
                "<Types></Types>",
            )
            archive.writestr(required_file, "<document></document>")

        return buffer.getvalue()

    # PDF
    def test_valid_pdf(self):
        self.assertTrue(
            self.validate_content(
                b"%PDF-1.4\nSample PDF content",
                ".pdf",
            )
        )

    def test_invalid_pdf(self):
        with self.assertRaises(ValueError):
            self.validate_content(b"Not a PDF", ".pdf")

    # DOCX
    def test_valid_docx(self):
        content = self.create_office_archive("word/document.xml")
        self.assertTrue(self.validate_content(content, ".docx"))

    # PPTX
    def test_valid_pptx(self):
        content = self.create_office_archive("ppt/presentation.xml")
        self.assertTrue(self.validate_content(content, ".pptx"))

    # XLSX
    def test_valid_xlsx(self):
        content = self.create_office_archive("xl/workbook.xml")
        self.assertTrue(self.validate_content(content, ".xlsx"))

    # Legacy Microsoft Office formats
    def test_valid_doc(self):
        self.assertTrue(
            self.validate_content(
                bytes.fromhex("D0 CF 11 E0 A1 B1 1A E1") + b"sample",
                ".doc",
            )
        )

    def test_valid_ppt(self):
        self.assertTrue(
            self.validate_content(
                bytes.fromhex("D0 CF 11 E0 A1 B1 1A E1") + b"sample",
                ".ppt",
            )
        )

    def test_valid_xls(self):
        self.assertTrue(
            self.validate_content(
                bytes.fromhex("D0 CF 11 E0 A1 B1 1A E1") + b"sample",
                ".xls",
            )
        )

    # TXT
    def test_valid_txt(self):
        self.assertTrue(
            self.validate_content(b"Hello Knowlix AI", ".txt")
        )

    # Markdown
    def test_valid_markdown(self):
        self.assertTrue(
            self.validate_content(b"# Knowlix AI\nDocument QA", ".md")
        )

    # CSV
    def test_valid_csv(self):
        self.assertTrue(
            self.validate_content(
                b"name,age\nAlice,25\nBob,30",
                ".csv",
            )
        )

    # HTML
    def test_valid_html(self):
        self.assertTrue(
            self.validate_content(
                b"<html><body>Hello</body></html>",
                ".html",
            )
        )

    # JSON
    def test_valid_json(self):
        self.assertTrue(
            self.validate_content(
                b'{"name": "Knowlix AI"}',
                ".json",
            )
        )

    def test_invalid_json(self):
        with self.assertRaises(ValueError):
            self.validate_content(b'{"name": }', ".json")

    # Invalid Office document
    def test_invalid_office_document(self):
        with self.assertRaises(ValueError):
            self.validate_content(
                b"This is not a DOCX file",
                ".docx",
            )

    # Invalid text encoding
    def test_invalid_text_encoding(self):
        with self.assertRaises(ValueError):
            self.validate_content(
                b"\xff\xfe\xfa",
                ".txt",
            )

    # Unsupported extension
    def test_unsupported_extension(self):
        with self.assertRaises(ValueError):
            self.validate_content(b"some content", ".exe")


if __name__ == "__main__":
    unittest.main(verbosity=2)
