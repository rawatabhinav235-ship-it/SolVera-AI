
from datetime import datetime, timezone

REQUIRED_DOCUMENTS = {
    "aadhaar": "AADHAAR_CARD",
    "pan": "PAN_CARD",
    "electricity": "ELECTRICITY_BILL"
}

BANK_DOCUMENT_TYPES = {
    "CANCELLED_CHEQUE",
    "BANK_PASSBOOK"
}

def verify_application(customer_details, document_results):
    """
    Verify Rana Solar Solution's exact seven-item checklist.

    document_results must contain:
    aadhaar, pan, electricity, bank

    Each document result is either None or a dictionary
    containing classification and processing findings.
    """

    checklist = {}

    # 1-3: Required document categories
    for field, expected_type in REQUIRED_DOCUMENTS.items():

        result = document_results.get(field)

        if result is None:
            status = "MISSING"

        elif result.get("processing_error"):
            status = "MANUAL_REVIEW"

        elif result.get("document_type") == "UNKNOWN":
            status = "MANUAL_REVIEW"

        elif result.get("document_type") != expected_type:
            status = "INCORRECT_DOCUMENT"

        elif (
            result.get("confidence") != "HIGH"
            or result.get("review_required", True)
        ):
            status = "MANUAL_REVIEW"

        else:
            status = "PRESENT"

        checklist[field] = {
            "expected_type": expected_type,
            "status": status
        }

    # 4: Cancelled cheque OR bank passbook
    bank_result = document_results.get("bank")

    if bank_result is None:
        bank_status = "MISSING"

    elif bank_result.get("processing_error"):
        bank_status = "MANUAL_REVIEW"

    elif bank_result.get("document_type") == "UNKNOWN":
        bank_status = "MANUAL_REVIEW"

    elif bank_result.get("document_type") not in BANK_DOCUMENT_TYPES:
        bank_status = "INCORRECT_DOCUMENT"

    elif (
        bank_result.get("confidence") != "HIGH"
        or bank_result.get("review_required", True)
    ):
        bank_status = "MANUAL_REVIEW"

    else:
        bank_status = "PRESENT"

    checklist["bank"] = {
        "expected_type": "CANCELLED_CHEQUE_OR_BANK_PASSBOOK",
        "status": bank_status
    }

    # 5-7: Customer contact and location information
    for field in ("mobile_number", "email_id", "home_location"):

        value = str(customer_details.get(field) or "").strip()

        checklist[field] = {
            "status": "PRESENT" if value else "MISSING"
        }

    statuses = [
        item["status"]
        for item in checklist.values()
    ]

    if any(s == "MANUAL_REVIEW" for s in statuses):
        overall_status = "MANUAL_REVIEW_REQUIRED"

    elif any(
        s in ("MISSING", "INCORRECT_DOCUMENT")
        for s in statuses
    ):
        overall_status = "CORRECTIONS_REQUIRED"

    else:
        overall_status = "READY_FOR_STAFF_REVIEW"

    return {
        "customer_name": customer_details.get("customer_name", ""),
        "checklist": checklist,
        "overall_status": overall_status,
        "staff_confirmation_required": True,
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "checklist_source": "RANA_SOLAR_SOLUTION"
    }


# SOLVERA VERIFICATION EXPLANATIONS

def explain_verification_status(
    field,
    checklist_item,
    document_result=None
):
    """
    Explain the existing verification result.
    Does not change checklist requirements or statuses.
    """

    status = checklist_item.get("status", "UNKNOWN")

    labels = {
        "aadhaar": "Aadhaar Card",
        "pan": "PAN Card",
        "electricity": "Electricity Bill",
        "bank": "Cancelled Cheque / Bank Passbook",
        "mobile_number": "Mobile Number",
        "email_id": "Email ID",
        "home_location": "Home Current Location"
    }

    label = labels.get(field, field)

    if status == "MISSING":
        return f"{label} has not been provided."

    if status == "PRESENT":
        if field in (
            "mobile_number", "email_id", "home_location"
        ):
            return (
                f"{label} has been provided. "
                "Its accuracy has not been independently verified."
            )

        return (
            f"{label} was identified by AI. "
            "Staff must confirm the original document."
        )

    if status == "INCORRECT_DOCUMENT":
        detected = (
            (document_result or {}).get(
                "document_type", "UNKNOWN"
            )
        )

        return (
            f"Expected {label}, but AI identified "
            f"{detected}. Staff should inspect the upload."
        )

    if status == "MANUAL_REVIEW":

        result = document_result or {}

        if result.get("processing_error"):
            return (
                f"{label} could not be processed. "
                "Staff must inspect the document."
            )

        detected = result.get(
            "document_type", "UNKNOWN"
        )

        confidence = result.get(
            "confidence", "LOW"
        )

        reason = str(
            result.get("reason") or ""
        ).strip()

        if detected == "UNKNOWN":
            message = (
                f"{label} could not be reliably classified."
            )

        elif confidence != "HIGH":
            message = (
                f"{label} was identified with "
                f"{confidence} confidence. "
                "Staff should confirm its category."
            )

        elif result.get("review_required"):
            message = (
                f"{label} was identified, but Gemini "
                "recommended manual review."
            )

        else:
            message = f"{label} requires staff review."

        if reason:
            message += f" AI explanation: {reason}"
        else:
            message += (
                " No specific AI explanation was provided."
            )

        return message

    return f"{label}: verification status unavailable."
