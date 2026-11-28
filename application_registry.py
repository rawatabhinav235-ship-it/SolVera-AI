
import re
import streamlit as st
from supabase import create_client

def register_application(
    application_fingerprint,
    employee_id
):
    """Register an application under the current employee."""

    if not re.fullmatch(
        r"[0-9a-f]{64}",
        str(application_fingerprint)
    ):
        raise ValueError("Invalid application fingerprint.")

    if not employee_id:
        raise PermissionError("Employee identity required.")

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

    client.auth.set_session(
        access_token,
        refresh_token
    )

    # Verify the authenticated user.
    user_response = client.auth.get_user()

    if (
        not user_response.user
        or str(user_response.user.id) != str(employee_id)
    ):
        raise PermissionError(
            "Employee identity verification failed."
        )

    # Register the application using the protected RPC.
    response = client.rpc(
        "solvera_register_application",
        {
            "p_application_fingerprint":
                application_fingerprint
        }
    ).execute()

    application_id = response.data

    if not application_id:
        raise RuntimeError(
            "Supabase did not return an application ID."
        )

    return str(application_id)
