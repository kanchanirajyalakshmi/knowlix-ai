
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import subprocess

from app.parsers.base import DocumentParser
from app.parsers.registry import ParserRegistry
from app.parsers.pdf_parser import PDFParser
from app.parsers.docx_parser import DOCXParser
from app.parsers.pptx_parser import PPTXParser
from app.parsers.legacy_office_parser import LegacyOfficeParser
from app.services.office_converter import convert_office_document


STORAGE_DIR = Path("tests/fixtures")


class TestParserRegistry(unittest.TestCase):

    def setUp(self):
        self.registry = ParserRegistry()

    def test_supported_extensions(self):
        self.assertEqual(
            len(self.registry.supported_extensions()),
            13,
        )

    def test_all_parsers_implement_interface(self):
        for extension in self.registry.supported_extensions():
            parser = self.registry.get_parser(extension)

            self.assertIsInstance(parser, DocumentParser)

    def test_unsupported_extension(self):
        with self.assertRaises(ValueError):
            self.registry.get_parser(".exe")

    def test_extension_without_dot(self):
        parser = self.registry.get_parser("pdf")
        self.assertIsInstance(parser, PDFParser)


class TestDocumentParsing(unittest.TestCase):

    def setUp(self):
        self.registry = ParserRegistry()

        self.sample_files = [
            "sample_test.pdf",
            "sample_test.docx",
            "sample_test.pptx",
            "sample_test.xlsx",
            "sample_test.xls",
            "sample_test.txt",
            "sample_test.md",
            "sample_test.csv",
            "sample_test.html",
            "sample_test.json",
            "legacy_test/test_document.doc",
            "legacy_test/test_presentation.ppt",
        ]

    def test_all_sample_documents(self):
        for filename in self.sample_files:
            with self.subTest(filename=filename):
                file_path = STORAGE_DIR / filename

                self.assertTrue(file_path.is_file())

                parser = self.registry.get_parser(
                    file_path.suffix
                )

                result = parser.parse(file_path)

                self.assertEqual(
                    result.filename,
                    file_path.name,
                )

                self.assertEqual(
                    result.file_type,
                    file_path.suffix.lstrip("."),
                )

                self.assertGreaterEqual(
                    result.total_sections,
                    0,
                )

                self.assertGreaterEqual(
                    result.total_characters,
                    0,
                )

    def test_legacy_doc_metadata(self):
        result = LegacyOfficeParser().parse(
            STORAGE_DIR / "legacy_test/test_document.doc"
        )

        self.assertEqual(result.file_type, "doc")
        self.assertEqual(
            result.metadata["converted_from"],
            ".doc",
        )

    def test_legacy_ppt_metadata(self):
        result = LegacyOfficeParser().parse(
            STORAGE_DIR / "legacy_test/test_presentation.ppt"
        )

        self.assertEqual(result.file_type, "ppt")
        self.assertEqual(
            result.metadata["converted_from"],
            ".ppt",
        )


class TestParserErrors(unittest.TestCase):

    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            PDFParser().parse("storage/does_not_exist.pdf")

    def test_wrong_extension(self):
        with self.assertRaises(ValueError):
            PDFParser().parse(STORAGE_DIR / "sample_test.txt")

    def test_invalid_json(self):
        from app.parsers.json_parser import JSONParser

        with TemporaryDirectory() as directory:
            invalid_file = Path(directory) / "invalid.json"
            invalid_file.write_text(
                '{"name": "Knowlix"',
                encoding="utf-8",
            )

            with self.assertRaises(ValueError):
                JSONParser().parse(invalid_file)


class TestOfficeConverter(unittest.TestCase):

    def test_unsupported_conversion_format(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "test.txt"
            source.write_text("Test", encoding="utf-8")

            with self.assertRaises(ValueError):
                convert_office_document(
                    source,
                    directory,
                )

    @patch("app.services.office_converter.subprocess.run")
    def test_conversion_failure(self, mock_run):
        mock_run.return_value = subprocess.CompletedProcess(
            args=[],
            returncode=1,
            stdout="",
            stderr="Simulated conversion failure",
        )

        with TemporaryDirectory() as directory:
            source = Path(directory) / "test.doc"
            source.write_bytes(b"test")

            with self.assertRaises(RuntimeError):
                convert_office_document(
                    source,
                    directory,
                )

    @patch("app.services.office_converter.subprocess.run")
    def test_conversion_timeout(self, mock_run):
        mock_run.side_effect = subprocess.TimeoutExpired(
            cmd="soffice",
            timeout=60,
        )

        with TemporaryDirectory() as directory:
            source = Path(directory) / "test.doc"
            source.write_bytes(b"test")

            with self.assertRaises(TimeoutError):
                convert_office_document(
                    source,
                    directory,
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
