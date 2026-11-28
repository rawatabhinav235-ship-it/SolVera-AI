
import streamlit as st
from supabase import create_client

def create_auth_client():
    """Create Supabase client for employee authentication."""

    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_PUBLISHABLE_KEY"]
    )


def login_employee(email, password):
    """Authenticate an employee using Supabase."""

    client = create_auth_client()

    response = client.auth.sign_in_with_password({
        "email": email,
        "password": password
    })

    if not response.user or not response.session:
        raise ValueError("Authentication failed.")

    if not is_authorized_employee(response.user.id):
        try:
            client.auth.sign_out()
        finally:
            raise PermissionError(
                "Employee account is not authorized."
            )

    st.session_state["employee_access_token"] = (
        response.session.access_token
    )

    st.session_state["employee_refresh_token"] = (
        response.session.refresh_token
    )

    st.session_state["employee_email"] = (
        response.user.email
    )

    st.session_state["employee_id"] = (
        response.user.id
    )

    return True


def validate_employee_session():
    """Validate the stored access token with Supabase."""

    token = st.session_state.get("employee_access_token")

    if not token:
        return False

    try:
        client = create_auth_client()

        response = client.auth.get_user(token)

        if not response.user:
            return False

        if not is_authorized_employee(response.user.id):
            return False

        st.session_state["employee_email"] = (
            response.user.email
        )

        st.session_state["employee_id"] = (
            response.user.id
        )

        return True

    except Exception:
        return False


def logout_employee():
    """Revoke Supabase session and clear local state."""

    access_token = st.session_state.get(
        "employee_access_token"
    )

    refresh_token = st.session_state.get(
        "employee_refresh_token"
    )

    if access_token and refresh_token:
        try:
            client = create_auth_client()

            client.auth.set_session(
                access_token,
                refresh_token
            )

            client.auth.sign_out()

        except Exception:
            # Clear local session even if remote logout fails.
            pass

    for key in (
        "employee_access_token",
        "employee_refresh_token",
        "employee_email",
        "employee_id",
        "solvera_verification",
        "solvera_document_results",
        "solvera_name_verification",
        # SOLVERA COMPLETE SESSION CLEANUP
        "solvera_application_id",
        "solvera_application_fingerprint",
        "solvera_approval",
        "solvera_approved_fingerprint",
        "solvera_audit_id",
        "solvera_secure_uploads",
        "solvera_bank_submitted",
        "solvera_employee_confirmation"
    ):
        st.session_state.pop(key, None)

    # Remove dynamically generated confirmation widgets.
    for key in list(st.session_state.keys()):
        if (
            key.startswith("solvera_confirm_")
            or key.startswith("solvera_bank_confirm_")
        ):
            st.session_state.pop(key, None)

    # SOLVERA LOGOUT WIDGET CLEANUP
    # Remove customer fields, uploads, and application state.
    for key in list(st.session_state.keys()):
        if (
            key.startswith("solvera_")
            or key.startswith("employee_")
        ):
            st.session_state.pop(key, None)


# SOLVERA AUTHORIZED EMPLOYEE CHECK

def is_authorized_employee(user_id):
    """Check approved Supabase employee IDs."""

    allowed_ids = st.secrets.get(
        "AUTHORIZED_EMPLOYEE_IDS", []
    )

    return bool(
        user_id
        and str(user_id) in {
            str(item) for item in allowed_ids
        }
    )

