from typing import Optional

from fastapi import APIRouter, status, Response, HTTPException, Query

from apps.depends import SessionDep, UserSession
from db.models import User
from schemas import UserResponseSchema, UserSchema, MessageSchema
from services.token import get_password_hash

router = APIRouter()


@router.get("/users/list/", response_model=list[Optional[UserResponseSchema]], status_code=status.HTTP_200_OK)
async def users_list(
    session: SessionDep,
    current_user: UserSession,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[Optional[UserResponseSchema]]:
    users = await User.get_all(
        session, order_by=[User.id.asc()], fields=[User.password], limit=limit, offset=offset
    )
    return users


@router.get('/users/', response_model=UserResponseSchema, status_code=status.HTTP_200_OK)
async def get_user_by_username(session: SessionDep, current_user: UserSession, username: str) -> UserResponseSchema | None:
    user: User | None = await User.get(session, User.username == username, fields=[User.password])
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.get('/user/', response_model=list[Optional[UserResponseSchema]], status_code=status.HTTP_200_OK)
async def get_user_by_first_name(
    session: SessionDep,
    current_user: UserSession,
    first_name: Optional[str] = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[Optional[UserResponseSchema]]:
    user = await User.get_all(
        session, User.first_name == first_name, order_by=[User.id.desc()],
        fields=[User.password], limit=limit, offset=offset
    )
    return user


@router.patch(
    '/user/{pk}', response_model=MessageSchema, status_code=status.HTTP_200_OK, response_model_exclude_none=True
)
async def update_user(
    session: SessionDep, current_user: UserSession, pk: int, user_data: UserSchema
) -> MessageSchema:
    update_data = user_data.model_dump(exclude_unset=True)
    if "password" in update_data:
        if update_data["password"] is not None:
            update_data["password"] = await get_password_hash(update_data["password"])
        else:
            update_data.pop("password")

    if not update_data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No fields provided for update")

    count = await User.update(session, User.id == pk, **update_data)
    if count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    await session.commit()
    return MessageSchema(status=True, message="User updated successfully")


@router.delete('/user/{pk}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(session: SessionDep, current_user: UserSession, pk: int):
    count = await User.delete(session, User.id == pk)
    if count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
