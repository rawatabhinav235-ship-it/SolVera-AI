
import streamlit as st
from supabase import create_client
from postgrest.exceptions import APIError

TABLE_NAME = "solvera_approval_audit"

ALLOWED_STATUSES = {
    "APPROVED_FOR_FORWARDING",
    "CORRECTIONS_REQUIRED",
    "MANUAL_REVIEW_REQUIRED"
}

def save_approval_audit(
    employee_id,
    application_fingerprint,
    approval_status
):
    """Save an approval event using employee authentication."""

    if approval_status not in ALLOWED_STATUSES:
        raise ValueError("Invalid approval status.")

    if not employee_id or not application_fingerprint:
        raise ValueError("Missing audit information.")

    access_token = st.session_state.get(
        "employee_access_token"
    )

    refresh_token = st.session_state.get(
        "employee_refresh_token"
    )

    if not access_token or not refresh_token:
        raise PermissionError(
            "Authenticated employee session required."
        )

    client = create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_PUBLISHABLE_KEY"]
    )

    # Authenticate the database request as the employee.
    client.auth.set_session(
        access_token,
        refresh_token
    )

    # Verify identity against Supabase.
    user_response = client.auth.get_user()

    if (
        not user_response.user
        or str(user_response.user.id) != str(employee_id)
    ):
        raise PermissionError(
            "Employee identity verification failed."
        )

    record = {
        "employee_id": str(employee_id),
        "application_fingerprint": str(
            application_fingerprint
        ),
        "approval_status": approval_status
    }

    # SOLVERA DUPLICATE AUDIT HANDLING

    try:
        response = (
            client.table(TABLE_NAME)
            .insert(record)
            .execute()
        )

        if not response.data:
            raise RuntimeError(
                "Audit record was not confirmed by Supabase."
            )

        return response.data[0]

    except APIError as error:

        # PostgreSQL unique constraint violation
        if str(error.code) != "23505":
            raise

        # Retrieve the existing record under employee RLS.
        existing = (
            client.table(TABLE_NAME)
            .select("id, employee_id, application_fingerprint, approval_status, created_at")
            .eq("employee_id", str(employee_id))
            .eq("application_fingerprint", str(application_fingerprint))
            .eq("approval_status", approval_status)
            .limit(1)
            .execute()
        )

        if not existing.data:
            raise RuntimeError(
                "Duplicate detected but existing audit "
                "record could not be verified."
            )

        return existing.data[0]
