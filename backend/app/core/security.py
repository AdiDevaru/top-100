import base64
import hashlib
import hmac
import json
import secrets
import time
from typing import Any

from app.core.config import get_settings


def create_user_secret(
    ip_address: str | None,
    web_fingerprint: str | None,
) -> str:
    """
    Build a unique secret key for a user using their IP, browser fingerprint,
    and random bytes.

    Stored in the `users` table so each guest or registered user has a unique identity key.
    """
    random_salt = secrets.token_hex(16)
    raw_value = f"{ip_address or 'unknown'}|{web_fingerprint or ''}|{random_salt}"

    return hashlib.sha256(raw_value.encode("utf-8")).hexdigest()


def create_token(payload: dict[str, Any], expires_seconds: int | None = None) -> str:
    """
    Sign a user payload dictionary into a compact, tamper-proof token string.

    Format: `<base64_payload>.<hmac_signature>`
    This lets endpoints read `user_id` directly from the token without querying the DB.
    """
    settings = get_settings()
    now = int(time.time())
    expiry = now + (expires_seconds or settings.GUEST_TOKEN_EXPIRE_SECONDS)

    # Attach issued-at ("iat") and expiration ("exp") timestamps
    full_payload = {**payload, "iat": now, "exp": expiry}
    json_bytes = json.dumps(full_payload, separators=(",", ":")).encode("utf-8")
    payload_b64 = base64.urlsafe_b64encode(json_bytes).decode("ascii").rstrip("=")

    # Sign the encoded payload using the server's secret key
    signature = hmac.new(
        settings.TOKEN_SECRET_KEY.encode("utf-8"),
        payload_b64.encode("ascii"),
        hashlib.sha256,
    ).digest()
    sig_b64 = base64.urlsafe_b64encode(signature).decode("ascii").rstrip("=")

    return f"{payload_b64}.{sig_b64}"


def decode_token(token: str) -> dict[str, Any] | None:
    """
    Verify a token's signature and expiry in memory (0 DB calls).

    Returns:
        dict: The decoded user payload (e.g. {"user_id": 12, "is_guest": True})
        None: If the token was tampered with, malformed, or expired.
    """
    try:
        payload_b64, sig_b64 = token.strip().split(".", 1)
    except ValueError:
        return None

    settings = get_settings()

    # Recompute the expected signature and compare safely
    expected_sig = hmac.new(
        settings.TOKEN_SECRET_KEY.encode("utf-8"),
        payload_b64.encode("ascii"),
        hashlib.sha256,
    ).digest()

    try:
        # Restore missing '=' padding before base64 decoding
        sig_padded = sig_b64 + "=" * (-len(sig_b64) % 4)
        provided_sig = base64.urlsafe_b64decode(sig_padded)
    except Exception:
        return None

    # compare_digest prevents timing attacks
    if not hmac.compare_digest(expected_sig, provided_sig):
        return None

    try:
        payload_padded = payload_b64 + "=" * (-len(payload_b64) % 4)
        payload = json.loads(base64.urlsafe_b64decode(payload_padded).decode("utf-8"))
    except Exception:
        return None

    # Check if the token has expired
    if int(payload.get("exp", 0)) < int(time.time()):
        return None

    return payload