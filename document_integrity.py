
import hashlib
import hmac

BUCKET = "solvera-customer-documents"

def verify_stored_document(
    authenticated_client,
    storage_path,
    expected_hash
):
    """
    Verify stored file bytes against the expected SHA-256 hash.

    The supplied client must already be authenticated
    and authorized for this document.
    """

    if not storage_path or not expected_hash:
        raise ValueError("Missing integrity information.")

    if (
        len(expected_hash) != 64
        or any(c not in "0123456789abcdef" for c in expected_hash)
    ):
        raise ValueError("Invalid SHA-256 hash.")

    stored_bytes = authenticated_client.storage.from_(
        BUCKET
    ).download(storage_path)

    actual_hash = hashlib.sha256(
        stored_bytes
    ).hexdigest()

    verified = hmac.compare_digest(
        actual_hash,
        expected_hash
    )

    return {
        "integrity_verified": verified,
        "expected_hash": expected_hash,
        "actual_hash": actual_hash,
        "size_bytes": len(stored_bytes)
    }
