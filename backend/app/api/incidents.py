from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.database import get_db
from app.models.incident import Incident
from app.models.alert import Alert
from app.services.ai import generate_incident_summary
from sqlalchemy import update
from sqlalchemy import desc
from uuid import UUID
from fastapi import Body
from uuid import UUID
from datetime import datetime
from sqlalchemy import update
from app.models.incident import Incident
from app.models.alert import Alert

router = APIRouter(prefix="/incidents", tags=["incidents"])


@router.get("/")
async def list_incidents(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Incident))
    incidents = result.scalars().all()

    return [
        {
            "id": str(i.id),
            "title": i.title,
            "status": i.status,
            "created_at": i.created_at
        }
        for i in incidents
    ]


@router.get("/{incident_id}")
async def incident_details(incident_id: str, db: AsyncSession = Depends(get_db)):

    result = await db.execute(
        select(Alert)
        .where(Alert.incident_id == incident_id)
        .order_by(Alert.created_at)
    )

    alerts = result.scalars().all()

    return {
        "incident_id": incident_id,
        "timeline": [
            {
                "time": a.created_at,
                "alert_type": a.alert_type,
                "severity": a.severity,
                "status": a.status,
                "description": a.description
            }
            for a in alerts
        ]
    }

@router.patch("/{incident_id}/status")
async def update_incident_status(
    incident_id: UUID,
    status: str,
    db: AsyncSession = Depends(get_db)
):
    stmt = update(Incident).where(Incident.id == incident_id).values(status=status)

    await db.execute(stmt)
    await db.commit()

    return {"status": f"incident updated to {status}"}

@router.get("/{incident_id}/summary")
async def incident_summary(incident_id: str, db: AsyncSession = Depends(get_db)):

    result = await db.execute(
        select(Alert)
        .where(Alert.incident_id == incident_id)
        .order_by(Alert.created_at)
    )

    alerts = result.scalars().all()

    if not alerts:
        return {"summary": "No alerts found"}

    timeline_text = "\n".join(
        f"{a.created_at} - {a.alert_type} - {a.severity} - {a.description}"
        for a in alerts
    )

    summary = generate_incident_summary(timeline_text)

    return {"summary": summary}

@router.post("/{incident_id}/chat")
async def incident_chat(
    incident_id: str,
    question: str,
    db: AsyncSession = Depends(get_db)
):

    result = await db.execute(
        select(Alert)
        .where(Alert.incident_id == incident_id)
        .order_by(Alert.created_at)
    )

    alerts = result.scalars().all()

    if not alerts:
        return {"response": "No alerts found for this incident."}

    timeline_text = "\n".join(
        f"{a.created_at} - {a.alert_type} - {a.severity} - {a.description}"
        for a in alerts
    )

    prompt = f"""
You are a cybersecurity SOC analyst.

Incident timeline:
{timeline_text}

User question:
{question}

Answer clearly and concisely.
"""

    import ollama

    response = ollama.chat(
        model="phi3",
        messages=[{"role": "user", "content": prompt}]
    )

    return {"response": response["message"]["content"]}

@router.get("/{incident_id}/playbook")
async def incident_playbook(
    incident_id: str,
    db: AsyncSession = Depends(get_db)
):

    result = await db.execute(
        select(Alert)
        .where(Alert.incident_id == incident_id)
        .order_by(Alert.created_at)
    )

    alerts = result.scalars().all()

    if not alerts:
        return {"playbook": "No alerts found"}

    timeline_text = "\n".join(
        f"{a.created_at} - {a.alert_type} - {a.severity} - {a.description}"
        for a in alerts
    )

    prompt = f"""
You are a cybersecurity incident responder.

Based on this incident timeline:

{timeline_text}

Recommend a structured response playbook.

Return:
1. Immediate containment actions
2. Investigation steps
3. Recovery actions
4. Long-term prevention advice
"""

    import ollama

    response = ollama.chat(
        model="llama3",
        messages=[{"role": "user", "content": prompt}]
    )

    return {"playbook": response["message"]["content"]}

@router.post("/create")
async def create_incident_from_alerts(
    alert_ids: list[UUID] = Body(...),
    db: AsyncSession = Depends(get_db),
):
    # 1️⃣ Fetch alerts
    result = await db.execute(
        select(Alert).where(Alert.id.in_(alert_ids))
    )
    alerts = result.scalars().all()

    if not alerts:
        return {"error": "No valid alerts found"}

    # 2️⃣ Create incident
    incident = Incident(
        title=f"Incident from {len(alerts)} alerts",
        status="open",
        created_at=datetime.utcnow(),
    )
    db.add(incident)
    await db.flush()  # get incident.id

    # 3️⃣ Attach alerts to incident
    for alert in alerts:
        alert.incident_id = incident.id

    await db.commit()

    return {
        "incident_id": incident.id,
        "title": incident.title,
        "alerts_linked": len(alerts),
    }