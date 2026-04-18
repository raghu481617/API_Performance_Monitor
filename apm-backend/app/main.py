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
from app.logic.ws_logic import redis_pubsub_listener, metrics_push_loop
from app.logic.auth_logic import ensure_indexes
from app.logic.project_logic import ensure_project_indexes
from app.logic.sdk_logic import ensure_event_indexes
from app.logic.alert_logic import ensure_alert_indexes
import asyncio

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    await init_db()
    await init_redis()
    await ensure_indexes()
    await ensure_project_indexes()
    await ensure_event_indexes()
    await ensure_alert_indexes()
    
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

# Register Routers
app.include_router(health_router)
app.include_router(auth_router)
app.include_router(project_router)
app.include_router(sdk_router)
app.include_router(events_router)
app.include_router(metrics_router)
app.include_router(ws_router)
app.include_router(alert_router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
