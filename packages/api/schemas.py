from datetime import datetime

from pydantic import BaseModel


class UserCreate(BaseModel):
    user_id: str
    first_name: str
    last_name: str


class UserUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None


class UserResponse(BaseModel):
    id: str
    first_name: str
    last_name: str
    created_at: datetime | None = None


class ProjectCreate(BaseModel):
    name: str


class ProjectUpdate(BaseModel):
    name: str | None = None


class ChangelogEntry(BaseModel):
    id: str
    action: str
    metadata: dict
    created_at: datetime | None = None


class SecretCreate(BaseModel):
    key: str
    value: str


class SecretUpdate(BaseModel):
    value: str


class SecretResponse(BaseModel):
    key: str
    value: str
    version: int
    created_at: datetime | None = None
    modified_at: datetime | None = None
