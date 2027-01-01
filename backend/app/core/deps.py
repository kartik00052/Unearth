"""FastAPI dependencies for DB sessions and authentication."""

from collections.abc import Callable, Iterator
from typing import Annotated

from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.core.errors import AuthRequiredError, PermissionDeniedError
from app.core.security import AuthContext, decode_token
from app.db.session import SessionLocal


def get_db() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session


def get_current_user(authorization: Annotated[str | None, Header()] = None) -> AuthContext:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise AuthRequiredError("Missing bearer authentication token")
    return decode_token(authorization.split(" ", 1)[1].strip())


def require_roles(*allowed: str) -> Callable[[AuthContext], AuthContext]:
    def _check(user: Annotated[AuthContext, Depends(get_current_user)]) -> AuthContext:
        if user.role not in allowed and user.role != "admin":
            raise PermissionDeniedError(f"Requires one of roles: {', '.join(allowed)}")
        return user

    return _check


DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[AuthContext, Depends(get_current_user)]
ReviewerUser = Annotated[AuthContext, Depends(require_roles("admin", "reviewer"))]
AdminUser = Annotated[AuthContext, Depends(require_roles("admin"))]
