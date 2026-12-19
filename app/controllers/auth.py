import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.deps import get_current_user
from app.exceptions import (
    ConflictError,
    UnauthorizedError,
)
from app.models import RefreshToken, User
from app.schemas import (
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenPair,
    UserOut,
)
from app.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["auth"])

logger = logging.getLogger("app.auth")


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(
    body: RegisterRequest,
    session: AsyncSession = Depends(get_session),
) -> UserOut:
    email = body.email.strip().lower()
    phone = body.phone.strip()

    existing = await session.scalar(
        select(User).where(
            (User.email == email) | (User.phone == phone),
            User.deleted_at.is_(None),
        )
    )
    logger.info(f"++++++++++ {existing}")

    if existing:
        raise ConflictError("User already exists")

    user = User(
        email=email,
        phone=phone,
        last_name=body.last_name,
        first_name=body.first_name,
        middle_name=body.middle_name,
        password_hash=hash_password(body.password),
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)

    logger.info("user registered", extra={"user_id": str(user.id)})

    return UserOut(
        id=str(user.id),
        email=user.email,
        phone=user.phone,
        last_name=user.last_name,
        first_name=user.first_name,
        middle_name=user.middle_name,
    )


@router.post("/login", response_model=TokenPair)
async def login(
    body: LoginRequest,
    session: AsyncSession = Depends(get_session),
) -> TokenPair:
    email = body.email.strip().lower()
    user = await session.scalar(
        select(User).where(User.email == email, User.deleted_at.is_(None))
    )
    if user is None or not user.is_active or not verify_password(body.password, user.password_hash):
        raise UnauthorizedError("Invalid credentials")

    access = create_access_token(str(user.id))
    refresh, jti, expires_at = create_refresh_token(str(user.id))

    session.add(RefreshToken(user_id=user.id, jti=jti, expires_at=expires_at))
    await session.commit()

    logger.info("user logged in", extra={"user_id": str(user.id)})

    return TokenPair(access_token=access, refresh_token=refresh)


@router.post("/refresh", response_model=TokenPair)
async def refresh(
    body: RefreshRequest,
    session: AsyncSession = Depends(get_session),
) -> TokenPair:
    try:
        payload = decode_token(body.refresh_token)
    except Exception:
        raise UnauthorizedError("Invalid token")

    if payload.get("type") != "refresh":
        raise UnauthorizedError("Invalid token type")

    jti = payload["jti"]
    token_row = await session.scalar(
        select(RefreshToken).where(
            RefreshToken.jti == jti,
            RefreshToken.revoked_at.is_(None),
        )
    )
    if token_row is None:
        raise UnauthorizedError("Token revoked")

    token_row.revoked_at = datetime.now(timezone.utc)

    access = create_access_token(payload["sub"])
    new_refresh, new_jti, expires_at = create_refresh_token(payload["sub"])
    session.add(RefreshToken(user_id=token_row.user_id, jti=new_jti, expires_at=expires_at))
    await session.commit()

    return TokenPair(access_token=access, refresh_token=new_refresh)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    body: RefreshRequest,
    session: AsyncSession = Depends(get_session),
) -> None:
    try:
        payload = decode_token(body.refresh_token)
    except Exception:
        return

    jti = payload.get("jti")
    if jti:
        token_row = await session.scalar(
            select(RefreshToken).where(RefreshToken.jti == jti)
        )
        if token_row and token_row.revoked_at is None:
            token_row.revoked_at = datetime.now(timezone.utc)
            await session.commit()


@router.get("/me", response_model=UserOut)
async def me(user: User = Depends(get_current_user)) -> UserOut:
    return UserOut(
        id=str(user.id),
        email=user.email,
        phone=user.phone,
        last_name=user.last_name,
        first_name=user.first_name,
        middle_name=user.middle_name,
    )
