from typing import Annotated

from fastapi import Depends, Header, HTTPException, status


def require_user_id(user_id: Annotated[str | None, Header(alias="X-User-Id")] = None) -> str:
    if user_id is None or user_id.strip() == "":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="X-User-Id header required",
        )
    return user_id.strip()


type UserIdDep = Annotated[str, Depends(require_user_id)]
