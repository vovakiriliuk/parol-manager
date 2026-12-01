from pydantic import BaseModel

from app.models.enums.status import Status
from app.models.enums.userRole import UserRole


class LoginRequest(BaseModel):
    login: str
    password: str


class RegisterRequest(BaseModel):
    full_name: str
    phone: str
    login: str
    password: str


class UserMe(BaseModel):
    id: int
    full_name: str
    phone: str
    login: str
    photo: str | None = None
    role: UserRole
    status: Status

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserMe
