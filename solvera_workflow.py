
import re
import requests
import streamlit as st

from supabase import create_client

BUCKET = "solvera-customer-documents"


def get_workflow_client():
    """Return a Supabase client authenticated as the employee."""

    access_token = st.session_state.get(
        "employee_access_token"
    )

    refresh_token = st.session_state.get(
        "employee_refresh_token"
    )

    if not access_token or not refresh_token:
        raise PermissionError("Employee login required.")

    client = create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_PUBLISHABLE_KEY"]
    )

    client.auth.set_session(
        access_token,
        refresh_token
    )

    user_response = client.auth.get_user()

    if not user_response.user:
        raise PermissionError("Invalid employee session.")

    employee_id = str(user_response.user.id)

    authorized = client.rpc(
        "solvera_is_authorized"
    ).execute()

    if authorized.data is not True:
        raise PermissionError("Employee not authorized.")

    return client, employee_id


def register_document_version(
    client,
    application_id,
    category,
    file_hash,
    extension
):
    """Reserve a registered document-version path."""

    response = client.rpc(
        "solvera_register_document_version",
        {
            "p_application_id": application_id,
            "p_category": category,
            "p_file_hash": file_hash,
            "p_extension": extension
        }
    ).execute()

    if not response.data:
        raise RuntimeError(
            "Document version registration failed."
        )

    return response.data[0]


def confirm_document_upload(client, version_id):
    """Confirm that a stored document exists."""

    response = client.rpc(
        "solvera_confirm_document_upload",
        {"p_version_id": version_id}
    ).execute()

    if response.data is not True:
        raise RuntimeError(
            "Document upload confirmation failed."
        )

    return True


def verify_document_integrity(client, version_id):
    """Invoke the trusted Supabase Edge Function."""

    session = client.auth.get_session()

    if not session or not session.access_token:
        raise PermissionError("Employee session unavailable.")

    url = (
        st.secrets["SUPABASE_URL"].rstrip("/")
        + "/functions/v1/solvera-verify-integrity"
    )

    response = requests.post(
        url,
        headers={
            "apikey": st.secrets[
                "SUPABASE_PUBLISHABLE_KEY"
            ],
            "Authorization":
                "Bearer " + session.access_token,
            "Content-Type": "application/json"
        },
        json={"version_id": version_id},
        timeout=40
    )

    if response.status_code != 200:
        raise RuntimeError(
            "Trusted document integrity verification failed."
        )

    result = response.json()

    if result.get("integrity_verified") is not True:
        raise ValueError(
            "Stored document failed integrity verification."
        )

    return result


def check_document_readiness(client, application_id):
    """Check latest verified versions of all four categories."""

    response = client.rpc(
        "solvera_documents_ready_for_review",
        {"p_application_id": application_id}
    ).execute()

    return response.data is True


def get_current_snapshot(client, application_id):
    """Return the current verified document snapshot."""

    response = client.rpc(
        "solvera_current_document_snapshot",
        {"p_application_id": application_id}
    ).execute()

    return response.data


def record_employee_review(
    client,
    application_id,
    checklist_status,
    name_status,
    employee_confirmed
):
    """Record the employee's review of the current snapshot."""

    response = client.rpc(
        "solvera_record_employee_review",
        {
            "p_application_id": application_id,
            "p_checklist_status": checklist_status,
            "p_name_status": name_status,
            "p_employee_confirmed": employee_confirmed
        }
    ).execute()

    if not response.data:
        raise RuntimeError("Employee review was not recorded.")

    return response.data


def confirm_bank_submission(client, fingerprint):
    """Record employee confirmation of bank submission."""

    if not re.fullmatch(r"[0-9a-f]{64}", str(fingerprint)):
        raise ValueError("Invalid application fingerprint.")

    response = client.rpc(
        "solvera_confirm_bank_submission",
        {"p_application_fingerprint": fingerprint}
    ).execute()

    if response.data is not True:
        raise RuntimeError(
            "Bank submission confirmation failed."
        )

    return True
