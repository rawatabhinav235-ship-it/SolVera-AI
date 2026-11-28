from pathlib import Path

import io
import pymupdf
from PIL import Image

MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_PDF_PAGES = 10

SUPPORTED_TYPES = {
    "application/pdf",
    "image/jpeg",
    "image/png"
}

def read_customer_document(filename, file_bytes):

    if not file_bytes:
        raise ValueError("Empty document uploaded.")

    if len(file_bytes) > MAX_FILE_SIZE:
        raise ValueError(
            "Document exceeds the 10 MB processing limit."
        )

    extension = Path(filename).suffix.lower()

    if extension == ".pdf":

        with pymupdf.open(
            stream=file_bytes,
            filetype="pdf"
        ) as pdf:

            if pdf.needs_pass:
                raise ValueError(
                    "Password-protected PDF requires review."
                )

            if pdf.page_count > MAX_PDF_PAGES:
                raise ValueError(
                    "PDF exceeds the 10-page processing limit."
                )

            text = "\n".join(
                page.get_text()
                for page in pdf
            ).strip()

            return {
                "filename": filename,
                "file_type": "PDF",
                "page_count": pdf.page_count,
                "extracted_text": text,
                "requires_vision": not bool(text),
                "processing_status": "READ"
            }

    elif extension in (".jpg", ".jpeg", ".png"):

        image = Image.open(io.BytesIO(file_bytes))
        image.verify()

        return {
            "filename": filename,
            "file_type": "IMAGE",
            "page_count": 1,
            "extracted_text": "",
            "requires_vision": True,
            "processing_status": "READ"
        }

    else:
        raise ValueError(
            "Unsupported file type. Upload PDF, JPG or PNG."
        )
