from pydantic import BaseModel


class ClientCreate(BaseModel):
    full_name: str
    phone: str


class ClientUpdate(BaseModel):
    full_name: str | None = None
    phone: str | None = None


class ClientOut(BaseModel):
    id: int
    full_name: str
    phone: str
    sources_count: int = 0
    passwords_count: int = 0


class ClientListResponse(BaseModel):
    items: list[ClientOut]
    total_clients: int
    total_passwords: int
