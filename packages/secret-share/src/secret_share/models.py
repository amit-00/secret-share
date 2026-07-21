from pydantic import BaseModel
from datetime import datetime


class User(BaseModel):
    id: str
    first_name: str
    last_name: str
    projects: list[str]
    created_at: datetime | None


class UserProject(BaseModel):
    stub: str
    secrets: list[str]
    changelog: list[str]
    created_at: datetime | None
    modified_at: datetime | None


class Secret(BaseModel):
    key: str
    value: bytes
    version: int
    created_at: datetime | None
    modified_at: datetime | None
