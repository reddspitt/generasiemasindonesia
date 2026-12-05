"""Shared FastAPI dependencies: current user, family-scope checks, audit."""
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import AuditLog, Family, FamilyMember, User
from .security import decode_access_token

bearer_scheme = HTTPBearer(auto_error=False)

COOKIE_NAME = "gei_token"


def _extract_token(request: Request, credentials: HTTPAuthorizationCredentials | None) -> str | None:
    """Read the JWT in order of reliability through sandbox preview proxies:
    1. ``?token=`` query parameter (preview proxies strip headers & cookies,
       but preserve the URL query string),
    2. HttpOnly cookie (works in normal deployments / direct browser),
    3. ``Authorization: Bearer`` header (Flutter app connecting directly).
    """
    token = request.query_params.get("token")
    if token:
        return token
    token = request.cookies.get(COOKIE_NAME)
    if token:
        return token
    if credentials is not None:
        return credentials.credentials
    return None


def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    token = _extract_token(request, credentials)
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
    user_id = decode_access_token(token)
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")
    user = db.scalar(select(User).where(User.id == user_id))
    if user is None or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Inactive user")
    return user


def get_current_admin(user: User = Depends(get_current_user)) -> User:
    if user.role not in ("admin_content", "admin_system"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return user


def get_owned_family(family_id: str, user: User, db: Session) -> Family:
    """Resolve a family and enforce ownership or explicit access grant."""
    family = db.scalar(select(Family).where(Family.id == family_id))
    if family is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Family not found")
    if user.role in ("admin_content", "admin_system"):
        return family
    if family.owner_id == user.id:
        return family
    membership = db.scalar(
        select(FamilyMember).where(
            FamilyMember.family_id == family_id, FamilyMember.user_id == user.id
        )
    )
    if membership is not None:
        return family
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No access to this family")


def audit(db: Session, user: User | None, action: str, detail: str | None = None) -> None:
    db.add(AuditLog(user_id=user.id if user else None, action=action, detail=detail))
    db.commit()
