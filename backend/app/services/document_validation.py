
import codecs
import csv
import json
import zipfile

from pathlib import Path


# Office Open XML formats
OFFICE_REQUIRED_FILES = {
    ".docx": "word/document.xml",
    ".pptx": "ppt/presentation.xml",
    ".xlsx": "xl/workbook.xml",
}

# Legacy Microsoft Office signature
OLE_SIGNATURE = bytes.fromhex("D0 CF 11 E0 A1 B1 1A E1")

# Security limits
CHUNK_SIZE = 64 * 1024
MAX_ZIP_ENTRIES = 1000
MAX_ZIP_UNCOMPRESSED_SIZE = 200 * 1024 * 1024
MAX_ZIP_ENTRY_SIZE = 50 * 1024 * 1024
MAX_COMPRESSION_RATIO = 100
MAX_JSON_SIZE = 10 * 1024 * 1024


def validate_text_encoding(path: Path) -> None:
    """Validate UTF-8 text incrementally."""

    decoder = codecs.getincrementaldecoder("utf-8-sig")()

    try:
        with path.open("rb") as file:
            while chunk := file.read(CHUNK_SIZE):
                decoder.decode(chunk)

            decoder.decode(b"", final=True)

    except UnicodeDecodeError as exc:
        raise ValueError(
            "File must contain valid UTF-8 text"
        ) from exc


def validate_csv(path: Path) -> None:
    """Read the complete CSV file without loading it all into memory."""

    try:
        with path.open(
            "r",
            encoding="utf-8-sig",
            newline="",
        ) as file:

            reader = csv.reader(file)

            for _ in reader:
                pass

    except (UnicodeDecodeError, csv.Error) as exc:
        raise ValueError("Invalid CSV document") from exc


def validate_json(path: Path) -> None:
    """Validate JSON with a bounded memory limit."""

    if path.stat().st_size > MAX_JSON_SIZE:
        raise ValueError(
            "JSON file exceeds the 10 MB validation limit"
        )

    try:
        with path.open(
            "r",
            encoding="utf-8-sig",
        ) as file:
            json.load(file)

    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("Invalid JSON document") from exc


def validate_office_archive(
    path: Path,
    extension: str,
) -> None:
    """Validate Office ZIP structure and enforce archive limits."""

    try:
        with zipfile.ZipFile(path, "r") as archive:

            entries = archive.infolist()

            if len(entries) > MAX_ZIP_ENTRIES:
                raise ValueError(
                    "Office document contains too many archive entries"
                )

            total_size = 0
            names = set()

            for entry in entries:

                if entry.flag_bits & 0x1:
                    raise ValueError(
                        "Encrypted Office documents are not supported"
                    )

                if entry.file_size > MAX_ZIP_ENTRY_SIZE:
                    raise ValueError(
                        "Office document contains an oversized entry"
                    )

                total_size += entry.file_size

                if total_size > MAX_ZIP_UNCOMPRESSED_SIZE:
                    raise ValueError(
                        "Office document exceeds the uncompressed size limit"
                    )

                if entry.file_size > 0:
                    ratio = entry.file_size / max(entry.compress_size, 1)

                    if ratio > MAX_COMPRESSION_RATIO:
                        raise ValueError(
                            "Office document has a suspicious compression ratio"
                        )

                names.add(entry.filename)

            required_file = OFFICE_REQUIRED_FILES[extension]

            if "[Content_Types].xml" not in names:
                raise ValueError("Invalid Office document")

            if required_file not in names:
                raise ValueError(
                    f"Invalid {extension.upper()} document"
                )

            # Read only the required document entry.
            with archive.open(required_file) as document:
                content = document.read(MAX_ZIP_ENTRY_SIZE + 1)

                if len(content) > MAX_ZIP_ENTRY_SIZE:
                    raise ValueError(
                        "Office document entry is too large"
                    )

                if not content.strip():
                    raise ValueError(
                        "Office document entry is empty"
                    )

    except zipfile.BadZipFile as exc:
        raise ValueError(
            "Invalid Office document archive"
        ) from exc


def validate_document_content(
    file_path: str | Path,
    file_extension: str,
) -> bool:
    """
    Perform basic document-format validation.

    Returns True when validation succeeds.
    Raises ValueError when validation fails.
    """

    path = Path(file_path)
    extension = file_extension.lower()

    if not path.exists() or not path.is_file():
        raise ValueError("Uploaded file does not exist")

    file_size = path.stat().st_size

    if file_size == 0:
        raise ValueError("File is empty")

    # PDF
    if extension == ".pdf":
        with path.open("rb") as file:
            signature = file.read(5)

        if signature != b"%PDF-":
            raise ValueError("Invalid PDF file")

        return True

    # DOCX, PPTX, XLSX
    if extension in OFFICE_REQUIRED_FILES:
        validate_office_archive(path, extension)
        return True

    # DOC, PPT, XLS
    if extension in {".doc", ".ppt", ".xls"}:
        with path.open("rb") as file:
            signature = file.read(8)

        if signature != OLE_SIGNATURE:
            raise ValueError(
                "Invalid legacy Microsoft Office document"
            )

        return True

    # TXT, MD, HTML
    if extension in {".txt", ".md", ".html"}:
        validate_text_encoding(path)
        return True

    # CSV
    if extension == ".csv":
        validate_csv(path)
        return True

    # JSON
    if extension == ".json":
        validate_json(path)
        return True

    raise ValueError("Unsupported document format")
