from pydantic import BaseModel

from app.models.enums.status import Status
from app.models.enums.userRole import UserRole


class UserCreate(BaseModel):
    full_name: str
    phone: str
    login: str
    password: str
    photo: str | None = None
    role: UserRole = UserRole.User
    status: Status = Status.Active


class UserUpdate(BaseModel):
    full_name: str | None = None
    phone: str | None = None
    login: str | None = None
    password: str | None = None
    photo: str | None = None
    role: UserRole | None = None
    status: Status | None = None


class UserOut(BaseModel):
    id: int
    full_name: str
    phone: str
    login: str
    photo: str | None = None
    role: UserRole
    status: Status
    clients_count: int = 0
    sources_count: int = 0
    passwords_count: int = 0


class UserListResponse(BaseModel):
    items: list[UserOut]
    total_users: int


class GrantPasswordAccessRequest(BaseModel):
    password_ids: list[int]


class GrantClientPasswordsRequest(BaseModel):
    password_ids: list[int] | None = None
