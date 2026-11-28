from typing import Annotated, TypeAlias

from fastapi import APIRouter, HTTPException, status, Body

from apps.depends import SessionDep, UserSession
from db.models import User
from schemas import RegisterSchema, TokenResponseSchema, LoginSchema, UserResponseSchema, MessageSchema
from services.token import (
    get_password_hash,
    verify_password,
    create_access_token,
    create_refresh_token,
    verify_token
)

router = APIRouter()

BodyStr: TypeAlias = Annotated[str, Body(embed=True)]


@router.post("/user/register", response_model=MessageSchema, status_code=status.HTTP_201_CREATED)
async def user_create(session: SessionDep, user: RegisterSchema):
    hashed_password = await get_password_hash(user.password)
    user_data = user.model_dump(exclude_unset=True)
    user_data["password"] = hashed_password
    new_user: User = await User.create(session, **user_data)
    await session.commit()
    return MessageSchema(status=True, message="User created successfully \nUser ID {}".format(new_user.id))


# ==========================================
# 2. TIZIMGA KIRISH (LOGIN)
# ==========================================
@router.post("/login", response_model=TokenResponseSchema)
async def login(session: SessionDep, data: LoginSchema) -> TokenResponseSchema:
    user = await User.get(session, User.username == data.username)
    if not user or not await verify_password(data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or password incorrect."
        )

    access_token = create_access_token(subject=str(user.id))
    refresh_token_ = create_refresh_token(subject=str(user.id))
    return TokenResponseSchema(
        access_token=access_token,
        refresh_token=refresh_token_,
        token_type="bearer",
    )


@router.post("/refresh", response_model=TokenResponseSchema)
async def refresh_token(refresh_token_: BodyStr) -> TokenResponseSchema:
    payload = verify_token(refresh_token_)

    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired refresh token.")

    token_subject = payload["sub"]
    new_access_token = create_access_token(subject=token_subject)
    new_refresh_token = create_refresh_token(subject=token_subject)

    return TokenResponseSchema(
        access_token=new_access_token,
        refresh_token=new_refresh_token,
        token_type="bearer",
    )


# ==========================================
# 4. JORIY FOYDALANUVCHI (ME)
# ==========================================
@router.get("/users/me", response_model=UserResponseSchema)
async def read_users_me(session: SessionDep, current_user: UserSession):
    user = await User.get(session, User.id == current_user, fields=[User.password])
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user
