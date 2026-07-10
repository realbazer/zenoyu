from fastapi import FastAPI
from src.api.v1_endpoints import router as api_router
from src.config import settings

app = FastAPI()

app.include_router(
    api_router,
    prefix="/api/v1",
)

@app.get("/health")
def health_check():
    return {"status": "healthy", "database_host": settings.POSTGRES_HOST}