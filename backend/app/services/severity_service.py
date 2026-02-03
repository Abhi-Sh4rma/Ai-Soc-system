from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime
import ollama
import re
import json
import time
from app.models.alert import Alert
from app.models.incident import Incident


async def run_severity_analysis(
    incident_id: str,
    db: AsyncSession,
):
    time.sleep(10)
    """
    Background worker:
    - fetch alerts
    - call Ollama
    - store severity + analyzed_at
    """

    # 1️⃣ Fetch incident
    incident_result = await db.execute(
        select(Incident).where(Incident.id == incident_id)
    )
    incident = incident_result.scalar_one_or_none()

    if not incident:
        return

    # If already analyzed, do nothing (idempotent safety)
    if incident.severity:
        return

    # 2️⃣ Fetch alerts
    result = await db.execute(
        select(Alert)
        .where(Alert.incident_id == incident_id)
        .order_by(Alert.created_at)
    )
    alerts = result.scalars().all()

    if not alerts:
        incident.severity = "LOW"
        incident.analyzed_at = datetime.utcnow()
        await db.commit()
        return

    # 3️⃣ Build timeline
    timeline_text = "\n".join(
        f"{a.created_at} | {a.alert_type} | {a.severity} | {a.description}"
        for a in alerts
    )

    prompt = f"""
You are a senior SOC analyst.

Based on the incident timeline below, classify the OVERALL incident severity.

Allowed values:
LOW, MEDIUM, HIGH, CRITICAL

Incident Timeline:
{timeline_text}

Respond ONLY in valid JSON like:
{{ "severity": "HIGH", "confidence": 0.85 }}
"""

    # 4️⃣ Call LLM (slow, background-safe)
    response = ollama.chat(
        model="phi3",
        messages=[{"role": "user", "content": prompt}]
    )

    raw_output = response["message"]["content"]

    try:
        json_match = re.search(r"\{[\s\S]*?\}", raw_output)
        parsed = json.loads(json_match.group())

        severity = parsed.get("severity", "MEDIUM")

    except Exception:
        severity = "MEDIUM"

    # 5️⃣ Persist result
    incident.severity = severity
    incident.analyzed_at = datetime.utcnow()
    await db.commit()
