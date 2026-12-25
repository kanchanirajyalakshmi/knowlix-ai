
import subprocess
import tempfile
from pathlib import Path


LIBREOFFICE_PATH = (
    "/Applications/LibreOffice.app/Contents/MacOS/soffice"
)

CONVERSION_FORMATS = {
    ".doc": "docx",
    ".ppt": "pptx",
}

CONVERSION_TIMEOUT = 60


def convert_office_document(
    file_path: str | Path,
    output_directory: str | Path,
) -> Path:
    """Convert legacy DOC or PPT files into modern Office formats."""

    source_path = Path(file_path).resolve()
    output_dir = Path(output_directory).resolve()

    if not source_path.is_file():
        raise FileNotFoundError(
            f"Source document not found: {source_path}"
        )

    extension = source_path.suffix.lower()

    output_format = CONVERSION_FORMATS.get(extension)

    if output_format is None:
        raise ValueError(
            f"Unsupported legacy Office format: {extension}"
        )

    if not Path(LIBREOFFICE_PATH).is_file():
        raise RuntimeError(
            "LibreOffice executable was not found."
        )

    output_dir.mkdir(parents=True, exist_ok=True)

    expected_output = output_dir / (
        f"{source_path.stem}.{output_format}"
    )

    with tempfile.TemporaryDirectory(
        prefix="knowlix_lo_profile_"
    ) as profile_directory:

        profile_uri = (
            Path(profile_directory).resolve().as_uri()
        )

        command = [
            LIBREOFFICE_PATH,
            "--headless",
            "--nologo",
            "--nodefault",
            "--nolockcheck",
            f"-env:UserInstallation={profile_uri}",
            "--convert-to",
            output_format,
            "--outdir",
            str(output_dir),
            str(source_path),
        ]

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=CONVERSION_TIMEOUT,
                check=False,
            )

        except subprocess.TimeoutExpired as exc:
            raise TimeoutError(
                f"Office conversion timed out: {source_path.name}"
            ) from exc

        except OSError as exc:
            raise RuntimeError(
                "Unable to execute LibreOffice."
            ) from exc

    if result.returncode != 0:
        raise RuntimeError(
            f"Office conversion failed: {result.stderr.strip()}"
        )

    if not expected_output.is_file():
        raise RuntimeError(
            f"Converted file was not created: {expected_output}"
        )

    if expected_output.stat().st_size == 0:
        expected_output.unlink()
        raise RuntimeError(
            "LibreOffice generated an empty converted file."
        )

    return expected_output
