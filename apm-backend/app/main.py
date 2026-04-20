from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.database import init_db
from app.redis_client import init_redis, close_redis
from app.routers.health_router import health_router
from app.routers.auth_router import auth_router
from app.routers.project_router import project_router
from app.routers.sdk_router import sdk_router
from app.routers.events_router import events_router
from app.routers.metrics_router import metrics_router
from app.routers.ws_router import ws_router
from app.routers.alert_router import alert_router
from app.routers.overview_router import overview_router
from app.routers.invite_router import invite_router
from app.routers.audit_router import router as audit_router
from app.routers.status_router import router as status_router
from app.logic.ws_logic import redis_pubsub_listener, metrics_push_loop
from app.logic.auth_logic import ensure_indexes
from app.logic.project_logic import ensure_project_indexes
from app.logic.sdk_logic import ensure_event_indexes
from app.logic.alert_logic import ensure_alert_indexes
from app.logic.invite_logic import ensure_invite_indexes
from app.logic.audit_logic import ensure_audit_indexes
from app.middleware.rate_limit_middleware import rate_limit_middleware
from fastapi import Request, status
from fastapi.responses import JSONResponse
import asyncio
import traceback
import logging

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    await init_db()
    await init_redis()
    await ensure_indexes()
    await ensure_project_indexes()
    await ensure_event_indexes()
    await ensure_alert_indexes()
    await ensure_invite_indexes()
    await ensure_audit_indexes()
    
    # Start Real-time background tasks
    asyncio.create_task(redis_pubsub_listener())
    asyncio.create_task(metrics_push_loop())
    
    yield
    # Shutdown logic
    await close_redis()

app = FastAPI(
    title="APM Backend",
    version="0.1.0",
    lifespan=lifespan
)

# Register Middleware
@app.middleware("http")
async def apply_rate_limit(request, call_next):
    return await rate_limit_middleware(request, call_next)

# CORS Middleware
origins = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://localhost:5174",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Exception Handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    # Log the full error internally
    logger.error(f"Unhandled exception on {request.url.path}: {exc}")
    logger.error(traceback.format_exc())
    
    # Return standard clean response to user
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An internal server error occurred. Please try again later."}
    )

# Register Routers
@app.get("/")
async def root():
    return {"message": "APM Backend is running", "docs": "/docs"}

# Versioned API Routes (v1)
app.include_router(health_router) # Keep health at root
app.include_router(auth_router, prefix="/api/v1")
app.include_router(project_router, prefix="/api/v1")
app.include_router(sdk_router, prefix="/api/v1")
app.include_router(events_router, prefix="/api/v1")
app.include_router(metrics_router, prefix="/api/v1")
app.include_router(ws_router, prefix="/api/v1")
app.include_router(alert_router, prefix="/api/v1")
app.include_router(overview_router, prefix="/api/v1")
app.include_router(invite_router, prefix="/api/v1")
app.include_router(audit_router, prefix="/api/v1")
app.include_router(status_router, prefix="/api/v1")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
