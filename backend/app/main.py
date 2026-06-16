from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.db.database import create_db
from app.api.routes_nodes import router as nodes_router
from app.api.routes_measurements import router as measurements_router
from app.api.routes_events import router as events_router
from app.api.routes_export import router as export_router
from app.api.routes_noise import router as noise_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db()
    yield


app = FastAPI(title="LärmWächter API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(nodes_router)
app.include_router(measurements_router)
app.include_router(events_router)
app.include_router(export_router)
app.include_router(noise_router)


@app.get("/health")
def health():
    return {"status": "ok"}
