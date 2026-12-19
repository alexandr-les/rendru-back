from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.exceptions import UnauthorizedError
from app.models import User
from app.security import decode_token

bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    session: AsyncSession = Depends(get_session),
) -> User:
    if credentials is None:
        raise UnauthorizedError("Not authenticated")

    try:
        payload = decode_token(credentials.credentials)
    except Exception as err:
        raise UnauthorizedError("Invalid token") from err

    if payload.get("type") != "access":
        raise UnauthorizedError("Invalid token type")

    user = await session.scalar(
        select(User).where(User.id == payload["sub"], User.deleted_at.is_(None))
    )
    if user is None or not user.is_active:
        raise UnauthorizedError("User not found or inactive")

    return user
