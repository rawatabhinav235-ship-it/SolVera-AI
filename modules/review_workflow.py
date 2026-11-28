
from solvera_workflow import (
    get_workflow_client,
    check_document_readiness,
    get_current_snapshot,
    record_employee_review
)

REQUIRED_FIELDS = (
    "aadhaar",
    "pan",
    "electricity",
    "bank",
    "mobile_number",
    "email_id",
    "home_location"
)


def prepare_employee_review(
    application_id,
    verification_result,
    name_result,
    employee_confirmed
):
    """Validate current findings and record employee review."""

    client, employee_id = get_workflow_client()

    if not check_document_readiness(client, application_id):
        raise ValueError(
            "Latest documents have not passed integrity verification."
        )

    checklist = verification_result.get("checklist", {})

    if not all(
        isinstance(checklist.get(field), dict)
        and checklist[field].get("status") == "PRESENT"
        for field in REQUIRED_FIELDS
    ):
        raise ValueError(
            "Seven-item checklist is not complete."
        )

    if name_result.get("overall_status") != "NAMES_MATCH":
        raise ValueError(
            "Customer name consistency requires review."
        )

    if employee_confirmed is not True:
        raise ValueError(
            "Employee confirmation is required."
        )

    snapshot = get_current_snapshot(
        client,
        application_id
    )

    if not snapshot:
        raise ValueError(
            "Current verified document snapshot unavailable."
        )

    review_id = record_employee_review(
        client,
        application_id,
        "COMPLETE",
        "NAMES_MATCH",
        True
    )

    return {
        "employee_id": employee_id,
        "review_id": review_id,
        "document_snapshot": snapshot,
        "review_recorded": True
    }
