
import re
import unicodedata

def normalize_person_name(name):
    """Normalize names for basic exact comparison."""

    if not isinstance(name, str):
        return ""

    value = unicodedata.normalize("NFKC", name)
    value = value.casefold()
    value = re.sub(r"[^\w\s]", " ", value)
    value = " ".join(value.split())

    return value


def compare_customer_names(customer_name, document_results):
    """
    Compare extracted names with registered customer name.

    Returns consistency findings, not identity authentication.
    """

    registered = normalize_person_name(customer_name)

    comparisons = {}
    mismatches = []
    missing_names = []

    for field in ("aadhaar", "pan", "electricity", "bank"):

        result = document_results.get(field)

        if result is None:
            continue

        extracted_name = result.get("person_name")

        if not extracted_name:
            comparisons[field] = {
                "extracted_name": None,
                "status": "NAME_NOT_FOUND"
            }
            missing_names.append(field)
            continue

        extracted = normalize_person_name(extracted_name)

        if not registered:
            status = "REGISTERED_NAME_MISSING"

        elif extracted == registered:
            status = "MATCH"

        else:
            status = "MISMATCH"
            mismatches.append(field)

        comparisons[field] = {
            "extracted_name": extracted_name,
            "status": status
        }

    if mismatches:
        overall_status = "NAME_MISMATCH"

    elif missing_names:
        overall_status = "NAME_REVIEW_REQUIRED"

    elif not registered:
        overall_status = "REGISTERED_NAME_MISSING"

    elif not comparisons:
        overall_status = "NO_DOCUMENT_NAMES"

    else:
        overall_status = "NAMES_MATCH"

    return {
        "registered_customer_name": customer_name,
        "comparisons": comparisons,
        "overall_status": overall_status,
        "mismatch_fields": mismatches,
        "missing_name_fields": missing_names,
        "identity_authenticated": False
    }
