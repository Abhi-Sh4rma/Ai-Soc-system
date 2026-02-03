from fastapi import FastAPI, Depends
from app.api.alerts import router as alert_router
from app.api.incidents import router as incident_router

from fastapi.middleware.cors import CORSMiddleware
from app.api.severity import router as severity_router
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_db, engine
from app.db.base import Base
from app.models.alert import Alert
from app.models.incident import Incident




app = FastAPI(title="AI SOC Assistant API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(alert_router)
app.include_router(incident_router)
app.include_router(severity_router)


@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.get("/")
async def root(db: AsyncSession = Depends(get_db)):
    return {"message": "Database connected successfully"}
