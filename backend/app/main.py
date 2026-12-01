from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import (
    auth_router,
    client_router,
    password_router,
    source_router,
    user_router,
)

app = FastAPI(title="Parol System API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router, prefix="/api")
app.include_router(source_router.router, prefix="/api")
app.include_router(password_router.router, prefix="/api")
app.include_router(client_router.router, prefix="/api")
app.include_router(user_router.router, prefix="/api")


@app.get("/api/health")
async def health():
    return {"status": "ok"}
