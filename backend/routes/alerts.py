from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from database import get_db
from services.alert_engine import get_alerts_for_fishermen, get_alerts_for_authority
from typing import Optional

router = APIRouter()

@router.get("/fishermen")
def fishermen_alerts(
    zone_id: Optional[int] = Query(None, description="Filter by zone"),
    db: Session = Depends(get_db)
):
    """API used by the Fishermen Mobile App to get their alerts."""
    alerts = get_alerts_for_fishermen(db, zone_id=zone_id)
    return {
        "count": len(alerts),
        "alerts": [
            {
                "id": a.id,
                "type": a.alert_type,
                "severity": a.severity,
                "zone_id": a.zone_id,
                "message": a.message,
                "created_at": str(a.created_at)
            } for a in alerts
        ]
    }

@router.get("/enforcement")
def enforcement_alerts(
    alert_type: Optional[str] = Query(None, description="pollution/fishing/species"),
    zone_id: Optional[int] = Query(None, description="Filter by zone"),
    db: Session = Depends(get_db)
):
    """API used by the Authority Dashboard to get violation alerts."""
    alerts = get_alerts_for_authority(db, alert_type=alert_type, zone_id=zone_id)
    return {
        "count": len(alerts),
        "alerts": [
            {
                "id": a.id,
                "type": a.alert_type,
                "severity": a.severity,
                "zone_id": a.zone_id,
                "message": a.message,
                "target": a.target_user,
                "created_at": str(a.created_at)
            } for a in alerts
        ]
    }
