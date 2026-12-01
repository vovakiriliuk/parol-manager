from pydantic import BaseModel


class SourceCreate(BaseModel):
    name: str
    logo: str | None = None


class SourceUpdate(BaseModel):
    name: str | None = None
    logo: str | None = None


class SourceOut(BaseModel):
    id: int
    name: str
    logo: str | None = None
    passwords_count: int = 0


class SourceListResponse(BaseModel):
    items: list[SourceOut]
    total_sources: int
    total_passwords: int
