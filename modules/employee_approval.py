
from datetime import datetime, timezone

def evaluate_employee_approval(
    verification_result,
    name_result,
    employee_id,
    employee_confirmed=False
):
    """Determine internal pre-submission review outcome."""

    checklist = verification_result.get("checklist", {})

    required_fields = {
        "aadhaar", "pan", "electricity", "bank",
        "mobile_number", "email_id", "home_location"
    }

    if not required_fields.issubset(checklist.keys()):
        return {
            "approval_status": "MANUAL_REVIEW_REQUIRED",
            "reason": "Verification checklist is incomplete.",
            "approved": False
        }

    statuses = [
        checklist[field].get("status")
        for field in required_fields
    ]

    name_status = name_result.get(
        "overall_status", "UNKNOWN"
    )

    if any(
        status in ("MISSING", "INCORRECT_DOCUMENT")
        for status in statuses
    ):
        outcome = "CORRECTIONS_REQUIRED"
        reason = "Required checklist items need correction."

    elif any(
        status != "PRESENT"
        for status in statuses
    ):
        outcome = "MANUAL_REVIEW_REQUIRED"
        reason = "One or more document findings require review."

    elif name_status != "NAMES_MATCH":
        outcome = "MANUAL_REVIEW_REQUIRED"
        reason = "Customer name consistency needs review."

    elif not employee_id:
        outcome = "MANUAL_REVIEW_REQUIRED"
        reason = "Authorized employee identity is required."

    elif not employee_confirmed:
        outcome = "AWAITING_EMPLOYEE_APPROVAL"
        reason = "Employee confirmation is pending."

    else:
        outcome = "APPROVED_FOR_FORWARDING"
        reason = (
            "All seven checklist items were identified "
            "and the employee confirmed the review."
        )

    return {
        "approval_status": outcome,
        "reason": reason,
        "approved": outcome == "APPROVED_FOR_FORWARDING",
        "employee_id": employee_id if employee_confirmed else None,
        "reviewed_at": (
            datetime.now(timezone.utc).isoformat()
            if employee_confirmed else None
        ),
        "bank_approval": False
    }
