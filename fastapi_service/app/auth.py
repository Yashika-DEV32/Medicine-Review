
import os
import jwt

from pathlib import Path
from dotenv import load_dotenv
from fastapi import Request, HTTPException, status


# Get FastAPI project directory
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")

# Get shared JWT secret
AUTH_TOKEN_SECRET = os.getenv("AUTH_TOKEN_SECRET")

if not AUTH_TOKEN_SECRET:
    raise ValueError(
        "AUTH_TOKEN_SECRET is missing from FastAPI .env"
    )


def get_current_user(request: Request):

    # Read JWT from HttpOnly cookie
    token = request.cookies.get("access_token")

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication token missing"
        )

    try:
        # Verify JWT signature and expiration
        payload = jwt.decode(
            token,
            AUTH_TOKEN_SECRET,
            algorithms=["HS256"]
        )

        # Extract Django user ID
        user_id = payload.get("sub")

        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User ID missing from token"
            )

        return {
            "id": int(user_id),
            "username": payload.get("username")
        }

    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token"
        )
