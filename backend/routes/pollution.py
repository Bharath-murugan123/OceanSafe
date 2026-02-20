"""
POLLUTION API ROUTES
====================
Endpoints for pollution data and predictions.
Used by both frontends to get zone-wise pollution status.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.models import PollutionReading, PollutionPrediction, CoastalZone

router = APIRouter()


@router.get("/readings")
def get_readings(db: Session = Depends(get_db)):
    """Get latest pollution readings for all zones."""
    zones = db.query(CoastalZone).all()
    result = []

    for zone in zones:
        reading = (
            db.query(PollutionReading)
            .filter(PollutionReading.zone_id == zone.id)
            .order_by(PollutionReading.recorded_at.desc())
            .first()
        )
        if reading:
            result.append({
                "zone_id": zone.id,
                "zone_name": zone.zone_name,
                "district": zone.district,
                "fecal_coliform": reading.fecal_coliform,
                "turbidity": reading.turbidity,
                "rainfall_mm": reading.rainfall_mm,
                "tide_level": reading.tide_level,
                "current_speed": reading.current_speed,
                "recorded_at": str(reading.recorded_at)
            })

    return {"count": len(result), "readings": result}


@router.get("/predictions")
def get_predictions(db: Session = Depends(get_db)):
    """Get latest ML predictions for all zones."""
    zones = db.query(CoastalZone).all()
    result = []

    for zone in zones:
        prediction = (
            db.query(PollutionPrediction)
            .filter(PollutionPrediction.zone_id == zone.id)
            .order_by(PollutionPrediction.predicted_at.desc())
            .first()
        )
        if prediction:
            result.append({
                "zone_id": zone.id,
                "zone_name": zone.zone_name,
                "district": zone.district,
                "risk_level": prediction.risk_level,
                "risk_score": prediction.risk_score,
                "predicted_at": str(prediction.predicted_at)
            })

    return {"count": len(result), "predictions": result}


@router.get("/zones")
def get_zones(db: Session = Depends(get_db)):
    """Get all coastal zones."""
    zones = db.query(CoastalZone).all()
    return {
        "count": len(zones),
        "zones": [
            {
                "id": z.id,
                "zone_name": z.zone_name,
                "district": z.district,
                "latitude": z.latitude,
                "longitude": z.longitude,
                "is_protected": z.is_protected
            } for z in zones
        ]
    }


@router.post("/run-prediction")
def trigger_prediction(db: Session = Depends(get_db)):
    """
    Manually trigger the ML prediction pipeline.
    In production this runs automatically at 4am.
    """
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

    try:
        from ml.pollution_model import train_model, run_predictions
        model, scaler = train_model(db)
        if model is None:
            return {"status": "error", "message": "Not enough data. Run mock data generator first."}
        run_predictions(model, scaler, db)
        return {"status": "success", "message": "Predictions complete! Check /alerts/fishermen"}
    except Exception as e:
        return {"status": "error", "message": str(e)}
