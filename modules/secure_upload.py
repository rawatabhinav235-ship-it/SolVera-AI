
import io
from pathlib import Path

import pymupdf
from PIL import Image, UnidentifiedImageError

MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_PDF_PAGES = 10

EXTENSIONS = {
    ".pdf": "PDF",
    ".jpg": "JPEG",
    ".jpeg": "JPEG",
    ".png": "PNG"
}

def validate_uploaded_file(filename, file_bytes):
    """Validate document format before AI processing."""

    if not isinstance(file_bytes, bytes) or not file_bytes:
        raise ValueError("Uploaded file is empty or invalid.")

    if len(file_bytes) > MAX_FILE_SIZE:
        raise ValueError("File exceeds the 10 MB limit.")

    extension = Path(filename).suffix.lower()

    if extension not in EXTENSIONS:
        raise ValueError("Unsupported file extension.")

    if extension == ".pdf":

        if not file_bytes.startswith(b"%PDF-"):
            raise ValueError("File is not a valid PDF.")

        try:
            with pymupdf.open(
                stream=file_bytes,
                filetype="pdf"
            ) as pdf:

                if pdf.needs_pass:
                    raise ValueError(
                        "Password-protected PDF requires review."
                    )

                if pdf.page_count == 0:
                    raise ValueError("PDF contains no pages.")

                if pdf.page_count > MAX_PDF_PAGES:
                    raise ValueError(
                        "PDF exceeds the 10-page limit."
                    )

                # Confirm every page can be accessed
                for page in pdf:
                    _ = page.rect

                return {
                    "valid": True,
                    "file_type": "PDF",
                    "page_count": pdf.page_count,
                    "size_bytes": len(file_bytes)
                }

        except ValueError:
            raise

        except Exception:
            raise ValueError(
                "PDF is corrupted or cannot be processed."
            )

    try:
        with Image.open(io.BytesIO(file_bytes)) as image:

            detected_format = image.format

            if detected_format != EXTENSIONS[extension]:
                raise ValueError(
                    "File extension does not match image format."
                )

            image.verify()

        return {
            "valid": True,
            "file_type": detected_format,
            "page_count": 1,
            "size_bytes": len(file_bytes)
        }

    except (UnidentifiedImageError, OSError):
        raise ValueError(
            "Image is corrupted or unsupported."
        )
