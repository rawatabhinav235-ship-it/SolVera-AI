
import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="SolVera AI | Rana Solar Solution",
    page_icon="☀️",
    layout="wide",
    initial_sidebar_state="expanded"
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOGO_PATH = PROJECT_ROOT / "assets" / "rana_solar_logo.png"

st.markdown("""
<style>
    .stApp {
        background: #F5F7FB;
        color: #14243A;
    }

    [data-testid="stSidebar"] {
        background: #11243A;
    }

    [data-testid="stSidebar"] * {
        color: #FFFFFF;
    }

    .hero {
        background: linear-gradient(110deg, #11243A, #20476B);
        padding: 30px;
        border-radius: 16px;
        color: white;
        margin-bottom: 24px;
    }

    .hero h1 {
        color: white;
        font-size: 34px;
        margin-bottom: 6px;
    }

    .hero p {
        color: #D8E6F3;
        font-size: 15px;
    }

    .section-heading {
        font-size: 22px;
        font-weight: 700;
        color: #14243A;
        margin-top: 16px;
        margin-bottom: 12px;
    }

    div.stButton > button[kind="primary"],
    div.stFormSubmitButton > button[kind="primary"] {
        background: #E8A51B;
        color: #14243A;
        border: none;
        font-weight: 700;
        border-radius: 9px;
    }

    div.stButton > button[kind="primary"]:hover,
    div.stFormSubmitButton > button[kind="primary"]:hover {
        background: #F2B83D;
        color: #14243A;
    }

    /* SOLVERA COMPLETE FORM COLOR FIX */

    /* Main page */
    .stApp {
        background-color: #F5F7FB !important;
        color: #14243A !important;
    }

    /* Form container */
    [data-testid="stForm"] {
        background-color: #FFFFFF !important;
        border: 1px solid #DCE4ED !important;
        border-radius: 16px !important;
        padding: 24px !important;
    }

    /* Form labels */
    [data-testid="stForm"] label,
    [data-testid="stForm"] label *,
    [data-testid="stForm"] .stMarkdown p {
        color: #14243A !important;
    }

    /* Text inputs and location field */
    [data-testid="stForm"] input,
    [data-testid="stForm"] textarea,
    [data-testid="stForm"] [data-baseweb="input"],
    [data-testid="stForm"] [data-baseweb="textarea"] {
        background-color: #FFFFFF !important;
        color: #14243A !important;
        border-color: #CBD5E1 !important;
    }

    [data-testid="stForm"] input::placeholder,
    [data-testid="stForm"] textarea::placeholder {
        color: #64748B !important;
    }

    /* File upload area */
    [data-testid="stForm"]
    [data-testid="stFileUploaderDropzone"] {
        background-color: #F8FAFC !important;
        border: 2px dashed #AFC2D6 !important;
        border-radius: 12px !important;
    }

    /* Upload text */
    [data-testid="stForm"]
    [data-testid="stFileUploaderDropzone"] *,
    [data-testid="stForm"]
    [data-testid="stFileUploader"] small {
        color: #334155 !important;
    }

    /* Upload button */
    [data-testid="stForm"]
    [data-testid="stFileUploaderDropzone"] button {
        background-color: #FFFFFF !important;
        color: #14243A !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 8px !important;
    }

    /* Radio button labels */
    [data-testid="stForm"]
    [data-testid="stRadio"] label,
    [data-testid="stForm"]
    [data-testid="stRadio"] label * {
        color: #14243A !important;
    }

    /* Main verification button */
    [data-testid="stForm"]
    [data-testid="stFormSubmitButton"] button {
        background-color: #E8A51B !important;
        color: #14243A !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        min-height: 48px !important;
    }

    [data-testid="stForm"]
    [data-testid="stFormSubmitButton"] button:hover {
        background-color: #F4BD45 !important;
    }

    /* Form headings */
    [data-testid="stForm"] h1,
    [data-testid="stForm"] h2,
    [data-testid="stForm"] h3 {
        color: #14243A !important;
    }

</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    if LOGO_PATH.exists():
        st.image(str(LOGO_PATH), width=170)

    st.markdown("### SolVera AI")
    st.caption("Rana Solar Solution")
    st.divider()

    st.markdown("**DOCUMENT VERIFICATION**")
    st.write("New Application")
    st.write("Verification Checklist")
    st.write("Reports")

    st.divider()
    st.caption("Employee verification workspace")


# SOLVERA EMPLOYEE LOGIN GATE

import sys

if str(PROJECT_ROOT / "modules") not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT / "modules"))

from employee_auth import (
    login_employee,
    validate_employee_session,
    logout_employee
)

if not validate_employee_session():

    # SOLVERA INVALID SESSION CLEANUP

    # Clear authentication, customer, and application
    # state when the employee session is invalid.
    for key in list(st.session_state.keys()):
        if (
            key.startswith("solvera_")
            or key.startswith("employee_")
        ):
            st.session_state.pop(key, None)

    st.markdown("""
    <div style="
        background:#FFFFFF;
        padding:28px;
        border-radius:16px;
        border:1px solid #E2E8F0;
        margin-top:20px;
    ">
        <h2 style="color:#14243A;">
            Employee Login
        </h2>
        <p style="color:#64748B;">
            Authorized Rana Solar Solution employees only.
        </p>
    </div>
    """, unsafe_allow_html=True)

    with st.form("employee_login_form"):

        email = st.text_input("Employee Email")

        password = st.text_input(
            "Password",
            type="password"
        )

        login_clicked = st.form_submit_button(
            "Secure Login",
            type="primary",
            use_container_width=True
        )

    if login_clicked:

        try:
            login_employee(
                email.strip(),
                password
            )

            st.rerun()

        except Exception:
            st.error(
                "Login failed. Please check your "
                "email and password."
            )

    st.stop()

# Authenticated employee
with st.sidebar:

    st.divider()

    st.caption(
        "Signed in as: "
        + str(st.session_state.get("employee_email", ""))
    )

    if st.button("Logout", use_container_width=True):

        logout_employee()
        st.rerun()


# Main header
st.markdown("""
<div class="hero">
    <h1>SolVera AI</h1>
    <p>Intelligent Solar Project Document Verification</p>
    <p>Rana Solar Solution | Employee Workspace</p>
</div>
""", unsafe_allow_html=True)

st.markdown(
    '<div class="section-heading">New Customer Application</div>',
    unsafe_allow_html=True
)

with st.form("customer_registration"):

    col1, col2 = st.columns(2)

    with col1:
        customer_name = st.text_input("Customer Name", key="solvera_customer_name")
        mobile_number = st.text_input("Mobile Number", key="solvera_mobile_number")
        email_id = st.text_input("Email ID", key="solvera_email_id")

    with col2:
        home_location = st.text_area(
            "Home Current Location",
            height=95,
            key="solvera_home_location"
        )

    st.markdown("### Upload Required Documents")

    aadhaar = st.file_uploader(
        "1. Aadhaar Card",
        type=["pdf", "jpg", "jpeg", "png"],
        key="solvera_aadhaar_upload"
    )

    pan = st.file_uploader(
        "2. PAN Card",
        type=["pdf", "jpg", "jpeg", "png"],
        key="solvera_pan_upload"
    )

    electricity = st.file_uploader(
        "3. Electricity Bill",
        type=["pdf", "jpg", "jpeg", "png"],
        key="solvera_electricity_upload"
    )

    bank_type = st.radio(
        "4. Bank Document",
        ["Cancelled Cheque", "Bank Passbook"],
        horizontal=True,
        key="solvera_bank_type"
    )

    bank_document = st.file_uploader(
        f"Upload {bank_type}",
        type=["pdf", "jpg", "jpeg", "png"],
        key="solvera_bank_upload"
    )

    submitted = st.form_submit_button(
        "Verify Documents with AI",
        type="primary",
        use_container_width=True
    )

if submitted:
    # SOLVERA AI VERIFICATION INTEGRATION

    import sys

    if str(PROJECT_ROOT / "modules") not in sys.path:
        sys.path.insert(
            0,
            str(PROJECT_ROOT / "modules")
        )

    from document_reader import read_customer_document
    from secure_upload import validate_uploaded_file
    from gemini_classifier import (
        classify_customer_document,
        MODEL_NAME
    )
    from classification_cache import (
        get_cached_classification,
        save_classification
    )
    from verification_rules import verify_application

    customer_details = {
        "customer_name": customer_name.strip(),
        "mobile_number": mobile_number.strip(),
        "email_id": email_id.strip(),
        "home_location": home_location.strip()
    }

    uploaded_documents = {
        "aadhaar": aadhaar,
        "pan": pan,
        "electricity": electricity,
        "bank": bank_document
    }

    # SOLVERA APPLICATION INTEGRITY INTEGRATION

    from application_integrity import create_application_fingerprint

    application_fingerprint = create_application_fingerprint(
        customer_details,
        uploaded_documents
    )

    # A new submission invalidates any previous approval.
    st.session_state.pop("solvera_approval", None)
    st.session_state.pop("solvera_approved_fingerprint", None)

    # Remove previous verification results before processing.
    st.session_state.pop("solvera_verification", None)
    st.session_state.pop("solvera_document_results", None)
    st.session_state.pop("solvera_name_verification", None)

    st.session_state["solvera_application_fingerprint"] = (
        application_fingerprint
    )

    # SOLVERA APPLICATION REGISTRATION

    from application_registry import register_application

    employee_id = st.session_state.get("employee_id")

    try:
        application_id = register_application(
            application_fingerprint,
            employee_id
        )

        st.session_state["solvera_application_id"] = (
            application_id
        )

        st.success(
            f"Application registered successfully: "
            f"{application_id}"
        )

    except Exception:
        st.session_state.pop(
            "solvera_application_id", None
        )

        st.error(
            "Application registration failed. "
            "Please contact the administrator."
        )

        st.stop()

    # SOLVERA SECURE STORAGE INTEGRATION

    from solvera_workflow import get_workflow_client
    from secure_document_pipeline import process_secure_upload

    try:
        storage_client, storage_employee_id = (
            get_workflow_client()
        )

        if str(storage_employee_id) != str(employee_id):
            raise PermissionError(
                "Employee session identity mismatch."
            )

        secure_upload_results = {}

        for category, uploaded_file in uploaded_documents.items():

            if uploaded_file is None:
                secure_upload_results[category] = None
                continue

            file_bytes = uploaded_file.getvalue()

            result = process_secure_upload(
                client=storage_client,
                employee_id=storage_employee_id,
                application_id=application_id,
                category=category,
                filename=uploaded_file.name,
                file_bytes=file_bytes
            )

            secure_upload_results[category] = result

        st.session_state["solvera_secure_uploads"] = (
            secure_upload_results
        )

        st.success(
            "Documents stored privately and "
            "integrity verification completed."
        )

    except Exception:

        st.session_state.pop(
            "solvera_secure_uploads", None
        )

        st.error(
            "Secure document storage failed. "
            "Verification has been stopped."
        )

        import logging
        logging.getLogger("solvera").exception(
            "Secure document upload failed"
        )

        st.stop()

    document_results = {}

    api_key = None

    try:
        api_key = st.secrets["GEMINI_API_KEY"]
    except (KeyError, FileNotFoundError):
        st.error(
            "Gemini API key is not configured. "
            "Verification cannot run."
        )

    if api_key:

        with st.spinner(
            "SolVera AI is analyzing customer documents..."
        ):

            for category, uploaded_file in uploaded_documents.items():

                if uploaded_file is None:
                    document_results[category] = None
                    continue

                try:
                    file_bytes = uploaded_file.getvalue()

                    # SOLVERA SECURE UPLOAD VALIDATION
                    validation = validate_uploaded_file(
                        uploaded_file.name,
                        file_bytes
                    )

                    if not validation["valid"]:
                        raise ValueError(
                            "Uploaded document failed validation."
                        )

                    reader_result = read_customer_document(
                        uploaded_file.name,
                        file_bytes
                    )

                    # SOLVERA SMART CLASSIFICATION CACHE

                    classification = get_cached_classification(
                        file_bytes,
                        MODEL_NAME
                    )

                    if classification is not None:
                        st.info(
                            f"Cached result: {uploaded_file.name}"
                        )

                    else:
                        classification = classify_customer_document(
                            uploaded_file.name,
                            file_bytes,
                            reader_result,
                            api_key
                        )

                        save_classification(
                            file_bytes,
                            MODEL_NAME,
                            classification
                        )

                        st.success(
                            f"AI processed: {uploaded_file.name}"
                        )

                    document_results[category] = classification

                except Exception as error:

                    document_results[category] = {
                        "processing_error": type(error).__name__,
                        "document_type": "UNKNOWN",
                        "confidence": "LOW",
                        "review_required": True
                    }

                    # SOLVERA PROCESSING ERROR DIAGNOSTIC
                    st.warning(
                        f"Could not process {uploaded_file.name}. "
                        "Staff review required."
                    )

                    st.error(
                        "Processing Error Type: "
                        + type(error).__name__
                    )

                    # Detailed errors remain in server logs.
                    import logging
                    logging.getLogger("solvera").exception(
                        "Document processing failed: %s",
                        uploaded_file.name
                    )

        verification_result = verify_application(
            customer_details,
            document_results
        )

        st.session_state["solvera_verification"] = (
            verification_result
        )

        st.session_state["solvera_document_results"] = (
            document_results
        )

        # SOLVERA CUSTOMER NAME CONSISTENCY

        from name_verification import compare_customer_names

        name_result = compare_customer_names(
            customer_details["customer_name"],
            document_results
        )

        st.session_state["solvera_name_verification"] = name_result

        # SOLVERA FINAL STATUS SYNCHRONIZATION

        if name_result["overall_status"] != "NAMES_MATCH":

            if verification_result["overall_status"] == "READY_FOR_STAFF_REVIEW":

                verification_result["overall_status"] = (
                    "MANUAL_REVIEW_REQUIRED"
                )

        st.session_state["solvera_verification"] = (
            verification_result
        )

        st.subheader("Customer Name Consistency Check")

        name_status = name_result["overall_status"]

        if name_status == "NAMES_MATCH":
            st.success(
                "No name discrepancies detected in the "
                "available extracted names."
            )

        elif name_status == "NAME_MISMATCH":
            st.error(
                "Potential customer name mismatch detected. "
                "Staff review required."
            )

        else:
            st.warning(
                "Customer name verification is incomplete. "
                "Staff review required."
            )

        for field, comparison in name_result["comparisons"].items():

            extracted = comparison["extracted_name"] or "Not found"
            status = comparison["status"]

            st.write(
                f"{field.upper()}: {extracted} — {status}"
            )

        st.caption(
            "Name comparison is a preliminary consistency "
            "check and does not authenticate identity."
        )


        st.subheader("AI Verification Summary")

        st.write(
            "Customer:",
            verification_result["customer_name"]
        )

        st.write(
            "Overall Status:",
            verification_result["overall_status"]
        )

        # SOLVERA DETAILED VERIFICATION RESULTS

        from verification_rules import explain_verification_status

        field_labels = {
            "aadhaar": "Aadhaar Card",
            "pan": "PAN Card",
            "electricity": "Electricity Bill",
            "bank": "Cancelled Cheque / Bank Passbook",
            "mobile_number": "Mobile Number",
            "email_id": "Email ID",
            "home_location": "Home Current Location"
        }

        for field, result in verification_result["checklist"].items():

            status = result["status"]

            explanation = explain_verification_status(
                field,
                result,
                document_results.get(field)
            )

            label = field_labels.get(field, field)

            message = f"{label} — {status}\n\n{explanation}"

            if status == "PRESENT":
                st.success(message)

            elif status == "MANUAL_REVIEW":
                st.warning(message)

            else:
                st.error(message)

        st.caption(
            "These are preliminary AI-assisted checks. "
            "Staff must review original documents before "
            "forwarding an application."
        )


        # SOLVERA PDF REPORT DOWNLOAD

        from report_generator import generate_verification_pdf

        st.divider()
        st.subheader("Download Verification Report")

        try:
            pdf_bytes = generate_verification_pdf(
                verification_result,
                document_results,
                customer_details,
                logo_path=LOGO_PATH,
                name_result=name_result
            )

            st.download_button(
                label="Download PDF Verification Report",
                data=pdf_bytes,
                file_name="SolVera_Verification_Report.pdf",
                mime="application/pdf",
                use_container_width=True
            )

            st.caption(
                "This report contains preliminary findings "
                "and requires employee confirmation."
            )

        except Exception:
            st.error(
                "Could not generate the verification PDF. "
                "Please review the processing results."
            )


    st.write("Customer:", customer_name or "Not provided")

    checklist = {
        "Aadhaar Card": aadhaar is not None,
        "PAN Card": pan is not None,
        "Electricity Bill": electricity is not None,
        "Cancelled Cheque / Bank Passbook": (
            bank_document is not None
        ),
        "Mobile Number": bool(mobile_number.strip()),
        "Email ID": bool(email_id.strip()),
        "Home Current Location": bool(home_location.strip())
    }

    st.subheader("Preliminary Submission Checklist")

    for item, present in checklist.items():
        if present:
            st.success(f"{item}: Provided")
        else:
            st.warning(f"{item}: Not provided")

    st.caption(
        "This checks submission presence only. "
        "Document contents have not been verified."
    )

st.divider()
st.caption(
    "SolVera AI | Rana Solar Solution. "
    "Employee review is required before forwarding "
    "documents to a banking partner."
)




# SOLVERA LIVE APPLICATION CHANGE CHECK

from application_integrity import create_application_fingerprint

current_customer_details = {
    "customer_name": customer_name.strip(),
    "mobile_number": mobile_number.strip(),
    "email_id": email_id.strip(),
    "home_location": home_location.strip()
}

current_uploaded_documents = {
    "aadhaar": aadhaar,
    "pan": pan,
    "electricity": electricity,
    "bank": bank_document
}

current_fingerprint = create_application_fingerprint(
    current_customer_details,
    current_uploaded_documents
)

verified_fingerprint = st.session_state.get(
    "solvera_application_fingerprint"
)

if (
    verified_fingerprint
    and current_fingerprint != verified_fingerprint
):
    # Invalidate results associated with previous inputs.
    for key in (
        "solvera_approval",
        "solvera_approved_fingerprint",
        "solvera_verification",
        "solvera_document_results",
        "solvera_name_verification",
        "solvera_secure_uploads",
        "solvera_audit_id",
        "solvera_bank_submitted"
    ):
        st.session_state.pop(key, None)

    st.warning(
        "Customer details or documents have changed. "
        "Please run verification again before approval."
    )


# SOLVERA PERSISTENT APPROVAL SECTION

if (
    "solvera_verification" in st.session_state
    and "solvera_name_verification" in st.session_state
    and "solvera_application_fingerprint" in st.session_state
):

    from employee_approval import evaluate_employee_approval
    from employee_auth import is_authorized_employee

    st.divider()
    st.subheader("Employee Review & Approval")

    verification = st.session_state["solvera_verification"]
    names = st.session_state["solvera_name_verification"]
    fingerprint = st.session_state["solvera_application_fingerprint"]

    employee_id = st.session_state.get("employee_id")

    if not is_authorized_employee(employee_id):
        st.error("Employee authorization required.")

    else:
        preliminary = evaluate_employee_approval(
            verification,
            names,
            employee_id,
            employee_confirmed=False
        )

        st.write(
            "Review Status:",
            preliminary["approval_status"]
        )

        st.info(preliminary["reason"])

        if preliminary["approval_status"] == "AWAITING_EMPLOYEE_APPROVAL":

            confirmed = st.checkbox(
                "I have reviewed the original documents "
                "and confirm the verification findings.",
                key="solvera_confirm_" + fingerprint
            )

            if st.button(
                "Approve for Bank Forwarding",
                type="primary",
                disabled=not confirmed,
                use_container_width=True
            ):

                approval = evaluate_employee_approval(
                    verification,
                    names,
                    employee_id,
                    employee_confirmed=True
                )

                if approval["approved"]:

                    # SOLVERA EMPLOYEE REVIEW WORKFLOW

                    from review_workflow import prepare_employee_review
                    from approval_audit import save_approval_audit

                    try:
                        application_id = st.session_state.get(
                            "solvera_application_id"
                        )

                        if not application_id:
                            raise ValueError(
                                "Registered application ID missing."
                            )

                        review_record = prepare_employee_review(
                            application_id=application_id,
                            verification_result=verification,
                            name_result=names,
                            employee_confirmed=True
                        )

                        if not review_record["review_recorded"]:
                            raise RuntimeError(
                                "Employee review was not recorded."
                            )

                        audit_record = save_approval_audit(
                            employee_id=employee_id,
                            application_fingerprint=fingerprint,
                            approval_status="APPROVED_FOR_FORWARDING"
                        )

                        st.session_state["solvera_approval"] = approval
                        st.session_state[
                            "solvera_approved_fingerprint"
                        ] = fingerprint

                        st.session_state["solvera_audit_id"] = (
                            audit_record["id"]
                        )

                        st.success(
                            "Application approved internally. "
                            "Approval recorded in Supabase."
                        )

                    except Exception as audit_error:

                        st.error(
                            "Approval could not be recorded. "
                            "Please contact the administrator."
                        )

                        import logging
                        logging.getLogger("solvera").exception(
                            "Approval audit save failed"
                        )

                else:
                    st.error("Approval blocked.")

        approved = st.session_state.get("solvera_approval")
        approved_fingerprint = st.session_state.get(
            "solvera_approved_fingerprint"
        )

        if (
            approved
            and approved.get("approved")
            and approved_fingerprint == fingerprint
        ):
            st.success(
                "Current application has an internal "
                "employee approval recorded in this session."
            )



# SOLVERA BANK SUBMISSION INTERFACE

if (
    st.session_state.get("solvera_approval")
    and st.session_state.get("solvera_application_id")
    and st.session_state.get("solvera_application_fingerprint")
):

    from solvera_workflow import (
        get_workflow_client,
        confirm_bank_submission
    )

    st.divider()
    st.subheader("Bank Submission Confirmation")

    fingerprint = st.session_state[
        "solvera_application_fingerprint"
    ]

    approved_fingerprint = st.session_state.get(
        "solvera_approved_fingerprint"
    )

    if approved_fingerprint != fingerprint:
        st.warning(
            "Application details have changed. "
            "A new employee review is required."
        )

    else:
        st.info(
            "Confirm submission only after the documents "
            "have actually been forwarded to the banking partner."
        )

        confirmed = st.checkbox(
            "I confirm that this application has been "
            "forwarded to the banking partner.",
            key="solvera_bank_confirm_" + fingerprint
        )

        if st.button(
            "Confirm Bank Submission",
            type="primary",
            disabled=not confirmed,
            use_container_width=True
        ):

            try:
                client, employee_id = get_workflow_client()

                confirm_bank_submission(
                    client,
                    fingerprint
                )

                st.session_state[
                    "solvera_bank_submitted"
                ] = True

                st.success(
                    "Bank submission confirmation "
                    "recorded successfully in Supabase."
                )

            except Exception:
                st.error(
                    "Bank submission could not be confirmed. "
                    "Please review the application status."
                )

                import logging
                logging.getLogger("solvera").exception(
                    "Bank submission confirmation failed"
                )
