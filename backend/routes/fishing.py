"""
FISHING VIOLATION API ROUTES
=============================
Endpoints for illegal fishing detection data.
Used ONLY by the Authority Dashboard.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from database import get_db
from models.models import FishingViolation, Vessel, CoastalZone
from typing import Optional

router = APIRouter()


@router.get("/violations")
def get_violations(
    violation_type: Optional[str] = Query(None, description="protected_zone / ais_loss / night_loitering"),
    zone_id: Optional[int] = Query(None, description="Filter by zone"),
    db: Session = Depends(get_db)
):
    """Get all fishing violations for authority dashboard."""
    query = db.query(FishingViolation)

    if violation_type:
        query = query.filter(FishingViolation.violation_type == violation_type)
    if zone_id:
        query = query.filter(FishingViolation.zone_id == zone_id)

    violations = query.order_by(FishingViolation.detected_at.desc()).all()

    return {
        "count": len(violations),
        "violations": [
            {
                "id": v.id,
                "vessel_id": v.vessel_id,
                "zone_id": v.zone_id,
                "violation_type": v.violation_type,
                "description": v.description,
                "detected_at": str(v.detected_at),
                "is_resolved": v.is_resolved
            } for v in violations
        ]
    }


@router.get("/vessels")
def get_vessels(db: Session = Depends(get_db)):
    """Get all tracked vessels with their current status."""
    vessels = db.query(Vessel).all()
    return {
        "count": len(vessels),
        "vessels": [
            {
                "id": v.id,
                "vessel_id": v.vessel_id,
                "vessel_name": v.vessel_name,
                "vessel_type": v.vessel_type,
                "latitude": v.latitude,
                "longitude": v.longitude,
                "speed_knots": v.speed_knots,
                "ais_active": v.ais_active,
                "last_seen": str(v.last_seen)
            } for v in vessels
        ]
    }


@router.post("/run-detection")
def trigger_detection(db: Session = Depends(get_db)):
    """Manually trigger the illegal fishing detection engine."""
    try:
        import sys, os
        sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        from services.fishing_detector import run_detection
        run_detection()
        return {"status": "success", "message": "Detection complete! Check /alerts/enforcement"}
    except Exception as e:
        return {"status": "error", "message": str(e)}


@router.patch("/violations/{violation_id}/resolve")
def resolve_violation(violation_id: int, db: Session = Depends(get_db)):
    """Mark a violation as resolved (authority action taken)."""
    violation = db.query(FishingViolation).filter(
        FishingViolation.id == violation_id
    ).first()

    if not violation:
        return {"status": "error", "message": "Violation not found"}

    violation.is_resolved = True
    db.commit()
    return {"status": "success", "message": f"Violation {violation_id} marked as resolved"}
