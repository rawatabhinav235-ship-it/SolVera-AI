
import hashlib
import uuid

from secure_upload import validate_uploaded_file
from solvera_workflow import (
    register_document_version,
    confirm_document_upload,
    verify_document_integrity
)

BUCKET = "solvera-customer-documents"

FILE_TYPES = {
    "PDF": (".pdf", "application/pdf"),
    "JPEG": (".jpg", "image/jpeg"),
    "PNG": (".png", "image/png")
}

CATEGORIES = {
    "aadhaar",
    "pan",
    "electricity",
    "bank"
}


def process_secure_upload(
    client,
    employee_id,
    application_id,
    category,
    filename,
    file_bytes
):
    """Upload and integrity-verify a versioned document."""

    if category not in CATEGORIES:
        raise ValueError("Unsupported document category.")

    application_id = str(uuid.UUID(str(application_id)))

    validation = validate_uploaded_file(
        filename,
        file_bytes
    )

    extension, mime_type = FILE_TYPES[
        validation["file_type"]
    ]

    file_hash = hashlib.sha256(file_bytes).hexdigest()

    # SOLVERA IDEMPOTENT DOCUMENT UPLOAD

    existing_response = (
        client.table("solvera_document_versions")
        .select(
            "id, version_number, storage_path, file_hash, "
            "upload_status, integrity_status"
        )
        .eq("application_id", application_id)
        .eq("employee_id", str(employee_id))
        .eq("document_category", category)
        .order("version_number", desc=True)
        .limit(1)
        .execute()
    )

    existing_versions = existing_response.data or []

    if existing_versions:

        latest = existing_versions[0]

        if latest["file_hash"] == file_hash:

            if (
                latest["upload_status"] == "UPLOADED"
                and latest["integrity_status"] == "VERIFIED"
            ):

                # Recheck the stored bytes before reuse.
                integrity = verify_document_integrity(
                    client,
                    latest["id"]
                )

                if integrity.get("integrity_verified") is True:

                    return {
                        "category": category,
                        "version_id": latest["id"],
                        "version_number": latest["version_number"],
                        "storage_path": latest["storage_path"],
                        "file_hash": file_hash,
                        "integrity_verified": True,
                        "reused_existing": True
                    }

            # A matching pending or failed version requires
            # controlled recovery, not another reservation.
            raise RuntimeError(
                "An existing version of this document needs "
                "administrator review or upload recovery."
            )

    # Reserve the exact storage path in Supabase.
    version = register_document_version(
        client,
        application_id,
        category,
        file_hash,
        extension
    )

    expected_prefix = (
        f"{employee_id}/{application_id}/"
    )

    storage_path = version["storage_path"]

    if not storage_path.startswith(expected_prefix):
        raise PermissionError(
            "Unexpected document storage path."
        )

    # Upload without overwriting existing versions.
    client.storage.from_(BUCKET).upload(
        path=storage_path,
        file=file_bytes,
        file_options={
            "content-type": mime_type,
            "upsert": "false"
        }
    )

    # Confirm the object exists.
    confirm_document_upload(
        client,
        version["version_id"]
    )

    # Verify stored bytes using the trusted Edge Function.
    integrity = verify_document_integrity(
        client,
        version["version_id"]
    )

    if integrity.get("integrity_verified") is not True:
        raise ValueError(
            "Document integrity verification failed."
        )

    return {
        "category": category,
        "version_id": version["version_id"],
        "version_number": version["version_number"],
        "storage_path": storage_path,
        "file_hash": file_hash,
        "integrity_verified": True
    }
