from fastapi import FastAPI
from contextlib import asynccontextmanager
from db.database import init_db
from core.vector_store import init_qdrant
from modules.signals.scheduler import scheduler

from modules.onboarding.router import router as onboarding_router
from modules.signals.router import router as signals_router
from modules.prospects.router import router as prospects_router
from modules.generation.router import router as generation_router
from dashboard.router import router as dashboard_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    init_qdrant()
    scheduler.start()
    yield
    # Shutdown
    scheduler.shutdown()

app = FastAPI(title="GTM RAG System", lifespan=lifespan)

app.include_router(onboarding_router)
app.include_router(signals_router)
app.include_router(prospects_router)
app.include_router(generation_router)
app.include_router(dashboard_router)

@app.get("/health")
def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
