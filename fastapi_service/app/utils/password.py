
import hashlib
import base64
import hmac


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against a Django PBKDF2-SHA256 hash.
    """

    try:
        algorithm, iterations, salt, stored_hash = hashed_password.split("$")

        if algorithm != "pbkdf2_sha256":
            return False

        iterations = int(iterations)

        calculated_hash = hashlib.pbkdf2_hmac(
            "sha256",
            plain_password.encode("utf-8"),
            salt.encode("utf-8"),
            iterations
        )

        calculated_hash = base64.b64encode(
            calculated_hash
        ).decode("ascii")

        return hmac.compare_digest(
            calculated_hash,
            stored_hash
        )

    except (ValueError, TypeError, AttributeError):
        return False


import secrets


def hash_password(plain_password: str) -> str:
    """Create a PBKDF2-SHA256 password hash."""

    algorithm = "pbkdf2_sha256"
    iterations = 600000
    salt = secrets.token_urlsafe(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        plain_password.encode("utf-8"),
        salt.encode("utf-8"),
        iterations
    )

    encoded_hash = base64.b64encode(
        password_hash
    ).decode("ascii")

    return f"{algorithm}${iterations}${salt}${encoded_hash}"
