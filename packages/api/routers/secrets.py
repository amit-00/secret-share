from fastapi import APIRouter, HTTPException, status
from secret_share.crypto import decrypt_secret, encrypt_secret
from secret_share.secret import (
    create_secret,
    delete_secret,
    get_all_secrets,
    get_secret,
    update_secret,
)

from config import get_encrypt_key
from schemas import SecretCreate, SecretResponse, SecretUpdate

router = APIRouter(prefix="/users/{user_id}/projects/{project_name}/secrets", tags=["secrets"])


def _to_response(key: str, secret: dict) -> SecretResponse:
    value = decrypt_secret(secret["value"], get_encrypt_key()).decode()
    return SecretResponse(
        key=key,
        value=value,
        version=secret["version"],
        created_at=secret.get("created_at"),
        modified_at=secret.get("modified_at"),
    )


@router.post("", response_model=SecretResponse, status_code=status.HTTP_201_CREATED)
async def create_secret_endpoint(user_id: str, project_name: str, payload: SecretCreate):
    encrypted_value = encrypt_secret(payload.value, get_encrypt_key())
    await create_secret(user_id, project_name, payload.key, encrypted_value)
    secret = await get_secret(user_id, project_name, payload.key)
    return _to_response(payload.key, secret)


@router.get("", response_model=list[SecretResponse])
async def list_secrets_endpoint(user_id: str, project_name: str):
    secrets = await get_all_secrets(user_id, project_name)
    return [_to_response(key, secret) for key, secret in secrets.items()]


@router.get("/{key}", response_model=SecretResponse)
async def get_secret_endpoint(user_id: str, project_name: str, key: str):
    secret = await get_secret(user_id, project_name, key)
    if not secret:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Key '{key}' does not exist in '{project_name}'",
        )
    return _to_response(key, secret)


@router.put("/{key}", response_model=SecretResponse)
async def update_secret_endpoint(user_id: str, project_name: str, key: str, payload: SecretUpdate):
    encrypted_value = encrypt_secret(payload.value, get_encrypt_key())
    await update_secret(user_id, project_name, key, encrypted_value)
    secret = await get_secret(user_id, project_name, key)
    return _to_response(key, secret)


@router.delete("/{key}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_secret_endpoint(user_id: str, project_name: str, key: str):
    await delete_secret(user_id, project_name, key)
