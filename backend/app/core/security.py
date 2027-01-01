"""JWT access tokens and argon2id password hashing."""

from datetime import UTC, datetime, timedelta
from typing import Any, Literal

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

from app.core.config import get_settings
from app.core.errors import AuthRequiredError

Role = Literal["viewer", "reviewer", "admin"]
ROLES: frozenset[str] = frozenset({"viewer", "reviewer", "admin"})

_hasher = PasswordHasher(time_cost=2, memory_cost=19456, parallelism=1)


class AuthContext:
    def __init__(self, user_id: str, tenant_id: str, role: str) -> None:
        self.user_id = user_id
        self.tenant_id = tenant_id
        self.role = role


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return _hasher.verify(password_hash, password)
    except (VerifyMismatchError, InvalidHashError):
        return False


def issue_token(user_id: str, tenant_id: str, role: str) -> str:
    now = datetime.now(UTC)
    payload: dict[str, Any] = {
        "sub": user_id,
        "tenant": tenant_id,
        "role": role,
        "iat": now,
        "exp": now + timedelta(hours=8),
    }
    return jwt.encode(payload, get_settings().jwt_secret.get_secret_value(), algorithm="HS256")


def decode_token(token: str) -> AuthContext:
    try:
        payload = jwt.decode(
            token,
            get_settings().jwt_secret.get_secret_value(),
            algorithms=["HS256"],
            options={"require": ["sub", "tenant", "role", "exp"]},
        )
    except jwt.PyJWTError as exc:
        raise AuthRequiredError("Invalid or expired authentication token") from exc
    role = str(payload["role"])
    if role not in ROLES:
        raise AuthRequiredError("Authentication token carries an unknown role")
    return AuthContext(str(payload["sub"]), str(payload["tenant"]), role)
