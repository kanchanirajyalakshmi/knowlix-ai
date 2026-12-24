from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.health import router as health_router
from app.core.config import settings
from app.api.database_health import router as database_health_router
from app.api.documents import router as documents_router

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.PROJECT_VERSION,
    description=(
        "Multi-Format Multimodal Document "
        "Question-Answering Assistant"
    ),
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(
    health_router,
    prefix=settings.API_V1_PREFIX,
)
app.include_router(
    database_health_router,
    prefix=settings.API_V1_PREFIX,
)
app.include_router(
    documents_router,
    prefix=settings.API_V1_PREFIX,
)


@app.get("/")
def root():
    return {
        "message": "Welcome to Knowlix AI",
        "description": (
            "One Platform. Every Document. Infinite Knowledge."
        ),
        "docs": "/docs",
    }
