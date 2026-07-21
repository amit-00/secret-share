from fastapi import APIRouter, status
from secret_share.user import create_user, delete_user, get_user_by_id, update_user

from schemas import UserCreate, UserResponse, UserUpdate

router = APIRouter(prefix="/users", tags=["users"])


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user_endpoint(payload: UserCreate):
    await create_user(payload.user_id, payload.first_name, payload.last_name)
    return await get_user_by_id(payload.user_id)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user_endpoint(user_id: str):
    return await get_user_by_id(user_id)


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user_endpoint(user_id: str, payload: UserUpdate):
    fields = payload.model_dump(exclude_unset=True)
    if fields:
        await update_user(user_id, **fields)
    return await get_user_by_id(user_id)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user_endpoint(user_id: str):
    await delete_user(user_id)
