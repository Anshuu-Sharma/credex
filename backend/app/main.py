from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.config import settings
from app.database import create_tables
import os


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    await create_tables()
    # Auto-seed demo entities
    from app.database import async_session
    from app.routers.demo import seed_demo_entities
    async with async_session() as db:
        try:
            await seed_demo_entities(db)
        except Exception as e:
            print(f"Demo seed warning: {e}")
    yield
    # Shutdown


app = FastAPI(title="Credex API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


from app.routers.onboarding import router as onboarding_router
from app.routers.dashboard import router as dashboard_router
from app.routers.ingestion import router as ingestion_router
from app.routers.extraction import router as extraction_router
from app.routers.analysis import router as analysis_router
from app.routers.report import router as report_router
from app.routers.demo import router as demo_router
from app.routers.chat import router as chat_router

app.include_router(onboarding_router)
app.include_router(dashboard_router)
app.include_router(ingestion_router)
app.include_router(extraction_router)
app.include_router(analysis_router)
app.include_router(report_router)
app.include_router(demo_router)
app.include_router(chat_router)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {str(exc)}"},
    )


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "credex-api"}
