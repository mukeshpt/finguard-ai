from datetime import datetime, timezone
from typing import Optional

from fastapi import Depends, Header, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.rate_limit import SlidingWindowRateLimiter, get_client_ip
from app.core.security import decode_access_token
from app.db.models import User, UserSession
from app.db.session import get_db


_settings = get_settings()
_limiter = SlidingWindowRateLimiter(
    max_requests=_settings.rate_limit_requests_per_minute,
    window_seconds=60,
)


def rate_limit_guard(request: Request) -> None:
    ip = get_client_ip(request)
    _limiter.check(f"{ip}:{request.url.path}")


def _resolve_user_from_header(
    authorization: Optional[str],
    db: Session,
) -> Optional[User]:
    if not authorization or not authorization.lower().startswith("bearer "):
        return None
    token = authorization.split(" ", 1)[1].strip()
    payload = decode_access_token(token)
    if not payload:
        return None

    user_id = payload.get("sub")
    jti = payload.get("jti")
    if not user_id or not jti:
        return None

    session_row = (
        db.query(UserSession)
        .filter(UserSession.token_jti == jti, UserSession.user_id == user_id, UserSession.revoked == False)
        .first()
    )
    if not session_row:
        return None

    exp = session_row.expires_at
    if exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    if exp < datetime.now(timezone.utc):
        return None

    return db.query(User).filter(User.id == user_id).first()


def get_current_user(
    authorization: Optional[str] = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    user = _resolve_user_from_header(authorization, db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required or session expired.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def get_optional_user(
    authorization: Optional[str] = Header(default=None),
    db: Session = Depends(get_db),
) -> Optional[User]:
    return _resolve_user_from_header(authorization, db)
