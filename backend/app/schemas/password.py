from datetime import datetime
from pydantic import BaseModel


class PasswordCreate(BaseModel):
    source_id: int
    client_id: int | None = None
    login: str
    password: str
    comment: str | None = None


class PasswordUpdate(BaseModel):
    source_id: int | None = None
    client_id: int | None = None
    login: str | None = None
    password: str | None = None
    comment: str | None = None


class PasswordOut(BaseModel):
    id: int
    source_id: int
    source_name: str
    source_logo: str | None = None
    client_id: int | None = None
    client_name: str | None = None
    login: str
    password: str
    comment: str | None = None
    users_count: int = 0


class PasswordListResponse(BaseModel):
    items: list[PasswordOut]
    total_passwords: int
    total_users_with_access: int = 0


class PasswordAccessUserOut(BaseModel):
    user_id: int
    full_name: str
    phone: str
    login: str
    created_at: datetime


class PasswordAccessGrant(BaseModel):
    user_id: int


class GeneratedPasswordOut(BaseModel):
    password: str


class BulkGenerateOut(BaseModel):
    updated_count: int
