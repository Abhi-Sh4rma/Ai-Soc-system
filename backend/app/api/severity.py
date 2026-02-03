from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.database import get_db
from app.models.incident import Incident
from app.services.severity_service import run_severity_analysis

router = APIRouter(prefix="/incidents", tags=["severity"])


@router.get("/{incident_id}/severity")
async def classify_severity(
    incident_id: str,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    # 1️⃣ Fetch incident
    result = await db.execute(
        select(Incident).where(Incident.id == incident_id)
    )
    incident = result.scalar_one_or_none()

    if not incident:
        return {"status": "not_found"}

    # 2️⃣ Cache hit → return immediately
    if incident.severity:
        return {
            "status": "done",
            "severity": incident.severity,
            "analyzed_at": incident.analyzed_at,
            "cached": True,
        }

    # 3️⃣ Enqueue background AI task
    background_tasks.add_task(
        run_severity_analysis,
        incident_id,
        db,
    )

    # 4️⃣ Return immediately (SOC-correct)
    return {
        "status": "processing",
        "message": "Severity analysis started in background",
    }
