from fastapi import APIRouter, Depends 
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import insert
from sqlalchemy import select
from app.db.database import get_db
from app.models.alert import Alert
from app.api.schemas import AlertCreate
from fastapi import Query
from sqlalchemy import select, desc
from sqlalchemy import func
from sqlalchemy import delete
from sqlalchemy import update
from app.models.incident import Incident
from sqlalchemy import update
from sqlalchemy import delete
from uuid import UUID



router = APIRouter()

@router.post("/alerts")
async def create_alert(alert: AlertCreate, db: AsyncSession = Depends(get_db)):

    # Check for existing incident with same alert type
    stmt = select(Incident).where(Incident.title == alert.alert_type)
    result = await db.execute(stmt)
    incident = result.scalar_one_or_none()

    if not incident:
        incident = Incident(title=alert.alert_type)
        db.add(incident)
        await db.commit()
        await db.refresh(incident)

    stmt = insert(Alert).values(
        alert_type=alert.alert_type,
        severity=alert.severity,
        source_ip=alert.source_ip,
        description=alert.description,
        status="new",
        incident_id=incident.id
    )

    await db.execute(stmt)
    await db.commit()

    return {
        "status": "alert stored",
        "incident_id": str(incident.id)
    }



@router.get("/alerts")
async def get_alerts(
    severity: str | None = Query(None),
    limit: int = Query(10, le=100),
    offset: int = Query(0),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Alert)

    if severity:
        stmt = stmt.where(func.lower(Alert.severity) == severity.lower().strip())

    stmt = stmt.order_by(desc(Alert.created_at)).limit(limit).offset(offset)

    result = await db.execute(stmt)
    alerts = result.scalars().all()

    return [
        {
            "id": str(a.id),
            "alert_type": a.alert_type,
            "severity": a.severity,
            "source_ip": a.source_ip,
            "description": a.description,
            "status": a.status,
            "created_at": a.created_at,
        }
        for a in alerts
    ]



@router.get("/alerts/stats")
async def alert_stats(db: AsyncSession = Depends(get_db)):
    total_stmt = select(func.count()).select_from(Alert)
    result_total = await db.execute(total_stmt)
    total = result_total.scalar()

    severity_stmt = (
        select(Alert.severity, func.count())
        .group_by(Alert.severity)
    )

    result_severity = await db.execute(severity_stmt)
    severity_counts = dict(result_severity.all())

    return {
        "total_alerts": total,
        "severity_breakdown": severity_counts
    }

@router.delete("/alerts/{alert_id}")
async def delete_alert(alert_id: UUID, db: AsyncSession = Depends(get_db)):
    stmt = delete(Alert).where(Alert.id == alert_id)
    await db.execute(stmt)
    await db.commit()

    return {"status": "alert deleted"}

@router.patch("/alerts/{alert_id}/status")
async def update_status(alert_id: UUID, status: str, db: AsyncSession = Depends(get_db)):
    stmt = update(Alert).where(Alert.id == alert_id).values(status=status)
    await db.execute(stmt)
    await db.commit()

    return {"status": f"alert updated to {status}"}

@router.delete("/alerts/purge")
async def purge_fake_alerts(db: AsyncSession = Depends(get_db)):

    stmt = delete(Alert).where(Alert.severity == "string")

    await db.execute(stmt)
    await db.commit()

    return {"status": "fake alerts removed"}