"""
SPECIES ADVISORY API ROUTES
============================
Endpoints for species advisory data.
Used by the Fishermen Mobile App to show migration warnings.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.models import SpeciesAdvisory, CoastalZone
from datetime import datetime

router = APIRouter()

MONTH_MAP = {
    "January": 1, "February": 2, "March": 3, "April": 4,
    "May": 5, "June": 6, "July": 7, "August": 8,
    "September": 9, "October": 10, "November": 11, "December": 12
}

def is_season_active(season_start, season_end):
    current_month = datetime.now().month
    start = MONTH_MAP.get(season_start, 1)
    end = MONTH_MAP.get(season_end, 12)
    if start <= end:
        return start <= current_month <= end
    return current_month >= start or current_month <= end


@router.get("/advisories")
def get_advisories(db: Session = Depends(get_db)):
    """Get all species advisories with current season status."""
    advisories = db.query(SpeciesAdvisory).filter(
        SpeciesAdvisory.is_active == True
    ).all()

    result = []
    for a in advisories:
        active = is_season_active(a.season_start, a.season_end)
        result.append({
            "id": a.id,
            "species_name": a.species_name,
            "season_start": a.season_start,
            "season_end": a.season_end,
            "zone_ids": a.zone_ids,
            "advisory_message": a.advisory_msg,
            "is_season_active": active,
            "status": "ACTIVE ⚠️" if active else "OFF SEASON ✅"
        })

    return {
        "current_month": datetime.now().strftime("%B"),
        "count": len(result),
        "advisories": result
    }


@router.get("/active")
def get_active_advisories(db: Session = Depends(get_db)):
    """Get ONLY currently active species advisories (for fishermen app)."""
    advisories = db.query(SpeciesAdvisory).filter(
        SpeciesAdvisory.is_active == True
    ).all()

    active = [
        {
            "species_name": a.species_name,
            "season": f"{a.season_start} - {a.season_end}",
            "zone_ids": a.zone_ids,
            "message": a.advisory_msg
        }
        for a in advisories
        if is_season_active(a.season_start, a.season_end)
    ]

    return {
        "current_month": datetime.now().strftime("%B"),
        "active_count": len(active),
        "active_advisories": active
    }


@router.post("/run-advisory")
def trigger_advisory(db: Session = Depends(get_db)):
    """Manually trigger species advisory alert generation."""
    try:
        from services.species_advisor import generate_species_alerts
        generate_species_alerts()
        return {
            "status": "success",
            "message": "Species advisories generated! Check /alerts/fishermen"
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}
