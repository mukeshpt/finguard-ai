from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, rate_limit_guard
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.db.models import Claim, Investigation, Report, User, UserSession
from app.db.session import get_db
from app.schemas.auth import (
    AuthTokenResponse,
    ChangePasswordRequest,
    UserLoginRequest,
    UserOut,
    UserProfileUpdateRequest,
    UserRegisterRequest,
)


router = APIRouter(prefix="/auth", tags=["Authentication"])


def _issue_session_token(db: Session, user: User) -> AuthTokenResponse:
    token, jti, expires_at = create_access_token(subject=user.id)
    session_row = UserSession(
        user_id=user.id,
        token_jti=jti,
        expires_at=expires_at,
        revoked=False,
    )
    db.add(session_row)
    db.commit()
    return AuthTokenResponse(
        access_token=token,
        expires_at=expires_at,
        user=UserOut.model_validate(user),
    )


@router.post("/register", response_model=AuthTokenResponse, status_code=status.HTTP_201_CREATED)
def register_user(
    payload: UserRegisterRequest,
    db: Session = Depends(get_db),
    _: None = Depends(rate_limit_guard),
):
    normalized_email = payload.email.strip().lower()
    existing = db.query(User).filter(User.email == normalized_email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = User(
        name=payload.name.strip(),
        email=normalized_email,
        password_hash=hash_password(payload.password),
        role="analyst",
        preferred_ai_provider="auto",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return _issue_session_token(db, user)


@router.post("/login", response_model=AuthTokenResponse)
def login_user(
    payload: UserLoginRequest,
    db: Session = Depends(get_db),
    _: None = Depends(rate_limit_guard),
):
    normalized_email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == normalized_email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    return _issue_session_token(db, user)


@router.post("/demo-login", response_model=AuthTokenResponse)
def demo_login(
    db: Session = Depends(get_db),
    _: None = Depends(rate_limit_guard),
):
    """Explicit 1-click sign-in for the clearly labeled Demo Analyst account."""
    demo_user = db.query(User).filter(User.email == "demo@finguard.ai").first()
    if not demo_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Demo analyst account is disabled on this server.",
        )
    return _issue_session_token(db, demo_user)


@router.post("/logout")
def logout_user(
    authorization: Optional[str] = Header(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization.split(" ", 1)[1].strip()
        payload = decode_access_token(token)
        if payload and payload.get("jti"):
            sess = (
                db.query(UserSession)
                .filter(UserSession.token_jti == payload["jti"], UserSession.user_id == current_user.id)
                .first()
            )
            if sess:
                sess.revoked = True
                db.commit()
    return {"message": "Successfully logged out and session revoked."}


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return UserOut.model_validate(current_user)


@router.patch("/profile", response_model=UserOut)
def update_profile(
    payload: UserProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.name is not None:
        current_user.name = payload.name.strip()
    if payload.preferred_ai_provider is not None:
        current_user.preferred_ai_provider = payload.preferred_ai_provider
    db.commit()
    db.refresh(current_user)
    return UserOut.model_validate(current_user)


@router.post("/change-password")
def change_password(
    payload: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.email == "demo@finguard.ai":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Demo analyst password cannot be modified.",
        )
    if not verify_password(payload.current_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect.",
        )
    current_user.password_hash = hash_password(payload.new_password)
    db.commit()
    return {"message": "Password updated successfully."}


@router.get("/stats")
def get_account_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    inv_count = db.query(Investigation).filter(Investigation.user_id == current_user.id).count()
    saved_count = (
        db.query(Investigation)
        .filter(Investigation.user_id == current_user.id, Investigation.is_saved == True)
        .count()
    )
    claims_count = (
        db.query(Claim)
        .join(Investigation, Claim.investigation_id == Investigation.id)
        .filter(Investigation.user_id == current_user.id)
        .count()
    )
    reports_count = db.query(Report).filter(Report.user_id == current_user.id).count()
    active_sessions = (
        db.query(UserSession)
        .filter(UserSession.user_id == current_user.id, UserSession.revoked == False)
        .count()
    )
    return {
        "total_investigations": inv_count,
        "saved_investigations": saved_count,
        "total_claims_checked": claims_count,
        "total_reports": reports_count,
        "active_sessions": active_sessions,
    }
