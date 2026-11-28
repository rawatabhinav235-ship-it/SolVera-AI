
import hashlib
import json

DOCUMENT_FIELDS = (
    "aadhaar",
    "pan",
    "electricity",
    "bank"
)

CUSTOMER_FIELDS = (
    "customer_name",
    "mobile_number",
    "email_id",
    "home_location"
)

def create_application_fingerprint(
    customer_details,
    uploaded_documents
):
    """
    Fingerprint customer information and uploaded files.

    Does not store raw document bytes.
    """

    customer = {
        field: str(
            customer_details.get(field) or ""
        ).strip()
        for field in CUSTOMER_FIELDS
    }

    documents = {}

    for field in DOCUMENT_FIELDS:
        uploaded = uploaded_documents.get(field)

        if uploaded is None:
            documents[field] = None
            continue

        file_bytes = uploaded.getvalue()

        documents[field] = hashlib.sha256(
            file_bytes
        ).hexdigest()

    payload = {
        "customer": customer,
        "documents": documents
    }

    serialized = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":")
    ).encode("utf-8")

    return hashlib.sha256(serialized).hexdigest()
