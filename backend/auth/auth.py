from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt


SECRET_KEY = "xyz-ai-development-secret"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")


users = {
    "student@example.com": {
        "password": "student123",
        "role": "student",
        "user_id": "S001"
    },
    "parent@example.com": {
        "password": "parent123",
        "role": "parent",
        "user_id": "P001"
    },
    "teacher@example.com": {
        "password": "teacher123",
        "role": "teacher",
        "user_id": "T001"
    },
    "principal@example.com": {
        "password": "principal123",
        "role": "principal",
        "user_id": "M001"
    }
}


def create_access_token(data: dict):

    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({
        "exp": expire
    })

    return jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


def authenticate_user(email: str, password: str):

    user = users.get(email)

    if not user:
        return None

    if user["password"] != password:
        return None

    return {
        "email": email,
        "role": user["role"],
        "user_id": user["user_id"]
    }


def get_current_user(token: str):

    try:

        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        email = payload.get("sub")
        role = payload.get("role")
        user_id = payload.get("user_id")

        if not email or not role or not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials"
            )

        return {
            "email": email,
            "role": role,
            "user_id": user_id
        }

    except Exception:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )