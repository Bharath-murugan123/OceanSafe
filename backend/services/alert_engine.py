"""
CENTRAL ALERT ENGINE
====================
This is the heart of OceanSafe.
All modules (pollution, fishing, species) call create_alert() to store alerts.
Both frontends (fishermen app + authority dashboard) read from this same table.
"""
from sqlalchemy.orm import Session
from models.models import Alert
from datetime import datetime


def create_alert(
    db: Session,
    alert_type: str,    # "pollution" / "fishing" / "species"
    severity: str,      # "safe" / "risky" / "warning"
    zone_id: int,
    message: str,
    target_user: str    # "fisherman" / "authority" / "both"
) -> Alert:
    """
    Creates and saves a new alert to the database.
    This is called by all three modules whenever a risk is detected.
    """
    alert = Alert(
        alert_type=alert_type,
        severity=severity,
        zone_id=zone_id,
        message=message,
        target_user=target_user,
        is_active=True
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    print(f"[ALERT CREATED] Type={alert_type} | Severity={severity} | Zone={zone_id} | For={target_user}")
    return alert


def get_alerts_for_fishermen(db: Session, zone_id: int = None):
    """Fetch alerts meant for fishermen (or all zones if zone_id not given)."""
    query = db.query(Alert).filter(
        Alert.target_user.in_(["fisherman", "both"]),
        Alert.is_active == True
    )
    if zone_id:
        query = query.filter(Alert.zone_id == zone_id)
    return query.order_by(Alert.created_at.desc()).all()


def get_alerts_for_authority(db: Session, alert_type: str = None, zone_id: int = None):
    """Fetch alerts for authority dashboard with optional filters."""
    query = db.query(Alert).filter(
        Alert.target_user.in_(["authority", "both"]),
        Alert.is_active == True
    )
    if alert_type:
        query = query.filter(Alert.alert_type == alert_type)
    if zone_id:
        query = query.filter(Alert.zone_id == zone_id)
    return query.order_by(Alert.created_at.desc()).all()


def deactivate_old_alerts(db: Session, alert_type: str, zone_id: int):
    """Deactivate previous alerts for a zone before adding new predictions."""
    db.query(Alert).filter(
        Alert.alert_type == alert_type,
        Alert.zone_id == zone_id
    ).update({"is_active": False})
    db.commit()
