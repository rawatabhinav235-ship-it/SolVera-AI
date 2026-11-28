
import uuid
import hashlib

import streamlit as st
from supabase import create_client

from secure_upload import validate_uploaded_file

BUCKET = "solvera-customer-documents"

ALLOWED_CATEGORIES = {
    "aadhaar",
    "pan",
    "electricity",
    "bank"
}

EXTENSIONS = {
    "PDF": (".pdf", "application/pdf"),
    "JPEG": (".jpg", "image/jpeg"),
    "PNG": (".png", "image/png")
}


def get_employee_storage_client(employee_id):
    """Create a Supabase client authenticated as the employee."""

    access_token = st.session_state.get(
        "employee_access_token"
    )

    refresh_token = st.session_state.get(
        "employee_refresh_token"
    )

    if not access_token or not refresh_token:
        raise PermissionError(
            "Employee authentication required."
        )

    client = create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_PUBLISHABLE_KEY"]
    )

    client.auth.set_session(
        access_token,
        refresh_token
    )

    user = client.auth.get_user().user

    if not user or str(user.id) != str(employee_id):
        raise PermissionError(
            "Employee identity verification failed."
        )

    authorization = client.rpc(
        "solvera_is_authorized"
    ).execute()

    if authorization.data is not True:
        raise PermissionError(
            "Employee is not authorized for document storage."
        )

    return client


def upload_application_document(
    employee_id,
    application_id,
    category,
    filename,
    file_bytes
):
    """Upload a validated document to private storage."""

    if category not in ALLOWED_CATEGORIES:
        raise ValueError("Unsupported document category.")

    # Ensure the application ID is a valid UUID.
    application_uuid = str(uuid.UUID(str(application_id)))

    validation = validate_uploaded_file(
        filename,
        file_bytes
    )

    file_type = validation["file_type"]

    extension, mime_type = EXTENSIONS[file_type]

    client = get_employee_storage_client(
        employee_id
    )

    # SOLVERA APPLICATION OWNERSHIP CHECK

    application_response = (
        client.table("solvera_application_retention")
        .select("id, employee_id, submission_status")
        .eq("id", application_uuid)
        .eq("employee_id", str(employee_id))
        .limit(1)
        .execute()
    )

    applications = application_response.data or []

    if len(applications) != 1:
        raise PermissionError(
            "Application does not belong to this employee."
        )

    if applications[0]["submission_status"] != "NOT_SUBMITTED":
        raise PermissionError(
            "Documents cannot be uploaded after bank submission."
        )

    storage_path = (
        f"{employee_id}/"
        f"{application_uuid}/"
        f"{category}{extension}"
    )

    # No overwrite: existing application files are protected.
    response = client.storage.from_(BUCKET).upload(
        path=storage_path,
        file=file_bytes,
        file_options={
            "content-type": mime_type,
            "upsert": "false"
        }
    )

    return {
        "category": category,
        "storage_path": storage_path,
        "file_hash": hashlib.sha256(
            file_bytes
        ).hexdigest(),
        "size_bytes": len(file_bytes),
        "uploaded": True
    }
