from fastapi import FastAPI
from contextlib import asynccontextmanager
from src.db.main import init_db
from src.auth.routes import auth_router
from src.api_keys.routes import api_router

@asynccontextmanager
async def life_span(app: FastAPI):
    print("server is starting...")
    await init_db()
    yield
    print("Server is stopped")


version = "v1"

app = FastAPI(
    title="token usage", description="Learning", version=version, lifespan=life_span
)

app.include_router(auth_router, prefix=f"/api/{version}/auth", tags=["auth"])
app.include_router(api_router, prefix=f"/api/{version}/api", tags=["api"])




