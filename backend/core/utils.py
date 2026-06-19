"""Cross-app utilities."""
import hashlib
import secrets
import uuid


def generate_case_number() -> str:
    """Generate a human-friendly case number, e.g. HY-2026-AB12CD."""
    from datetime import datetime
    year = datetime.now().year
    return f"HY-{year}-{secrets.token_hex(3).upper()}"


def hash_tracking_token(token: str) -> str:
    """One-way hash for anonymous tracking tokens (Section 6.4)."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def generate_tracking_token() -> str:
    return secrets.token_urlsafe(24)
