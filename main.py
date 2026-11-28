from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.openapi.utils import get_openapi
from starlette.middleware.sessions import SessionMiddleware

from admin.app import admin
from apps import main_router, exception_handler
from core.logging import setup_logging
from core.settings import Settings
from db.base import Base
from db.sessions import engine

setup_logging(debug=Settings.DEBUG)


# ==========================================
# 1. LIFESPAN (Ilova hayotiy sikli)
# ==========================================
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    if not Settings.IS_PROD:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(
    title="Fast API",
    version="0.142.2",
    lifespan=lifespan,
    docs_url="/docs" if not Settings.IS_PROD else None,
    redoc_url="/redoc" if not Settings.IS_PROD else None,
)

app.add_middleware(GZipMiddleware, minimum_size=1000)

app.add_middleware(
    CORSMiddleware,
    allow_origins=Settings.CORS_ORIGINS,
    allow_credentials="*" not in Settings.CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. Session Middleware
app.add_middleware(
    SessionMiddleware,
    secret_key=Settings.SESSION_SECRET_KEY,
    max_age=14 * 24 * 60 * 60,
    same_site="lax",
    https_only=Settings.HTTPS_ONLY,
)


# ==========================================
# 4. SWAGGER OPENAPI SECURITY OVERRIDE
# ==========================================
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title="My Super API",
        version="1.0.0",
        description="JWT Authentication bilan himoyalangan API",
        routes=app.routes,
    )

    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
        }
    }
    public_paths = ["/auth/login", "/auth/user/register", "/docs", "/redoc", "/openapi.json"]

    for path, path_item in openapi_schema["paths"].items():
        if path not in public_paths:
            for operation in path_item.values():
                operation.setdefault("security", []).append({"BearerAuth": []})

    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.include_router(main_router)
admin.mount_to(app)
app.openapi = custom_openapi
exception_handler(app)
