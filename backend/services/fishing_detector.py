"""
ILLEGAL FISHING DETECTOR
=========================
Applies geofence + rule checks on AIS vessel data.
Detects 3 types of violations:
  1. Protected zone intrusion
  2. AIS signal loss (suspicious - vessel hiding)
  3. Night-time loitering (slow speed at night in fishing zone)

Violations are stored in database and alerts sent to authority dashboard.

Usage: python services/fishing_detector.py
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import math
from datetime import datetime
from database import SessionLocal, engine, Base
from models.models import Vessel, CoastalZone, FishingViolation
from services.alert_engine import create_alert, deactivate_old_alerts

Base.metadata.create_all(bind=engine)

# ── Detection Rules ────────────────────────────────────────────────────────────
PROTECTED_ZONE_RADIUS_KM = 5.0   # Vessels within 5km of protected zone = violation
AIS_LOSS_ALERT = True             # Alert when AIS signal is lost
NIGHT_HOURS = list(range(20, 24)) + list(range(0, 6))  # 8pm to 6am
LOITER_SPEED_KNOTS = 2.0          # Below this speed at night = loitering


def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculate distance in KM between two GPS coordinates.
    Uses Haversine formula (standard GPS distance calculation).
    """
    R = 6371  # Earth radius in km
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    return R * 2 * math.asin(math.sqrt(a))


def check_protected_zone_intrusion(vessel, protected_zones):
    """Check if vessel is inside a protected marine zone."""
    for zone in protected_zones:
        distance = haversine_distance(
            vessel.latitude, vessel.longitude,
            zone.latitude, zone.longitude
        )
        if distance <= PROTECTED_ZONE_RADIUS_KM:
            return True, zone, distance
    return False, None, None


def check_ais_loss(vessel):
    """Check if vessel has turned off AIS transponder (suspicious)."""
    return not vessel.ais_active


def check_night_loitering(vessel):
    """Check if vessel is moving very slowly at night (possible illegal fishing)."""
    current_hour = datetime.now().hour
    is_night = current_hour in NIGHT_HOURS
    is_slow = vessel.speed_knots <= LOITER_SPEED_KNOTS
    return is_night and is_slow and vessel.ais_active


def run_detection():
    """
    Main detection engine.
    Scans all vessels and creates violations + alerts for any rule breaks.
    """
    db = SessionLocal()

    try:
        vessels = db.query(Vessel).all()
        zones = db.query(CoastalZone).all()
        protected_zones = [z for z in zones if z.is_protected]

        if not vessels:
            print("❌ No vessels found! Run ais_generator.py first.")
            return

        print(f"🔍 Scanning {len(vessels)} vessels for violations...")
        print(f"   Protected zones: {len(protected_zones)}")
        print()

        violations_found = 0
        alerts_created = 0

        # Clear old fishing alerts
        for zone in zones:
            deactivate_old_alerts(db, "fishing", zone.id)

        for vessel in vessels:
            vessel_violations = []

            # ── Rule 1: Protected Zone Intrusion ──────────────────────────────
            intruding, zone, distance = check_protected_zone_intrusion(
                vessel, protected_zones
            )
            if intruding:
                violation = FishingViolation(
                    vessel_id=vessel.vessel_id,
                    zone_id=zone.id,
                    violation_type="protected_zone",
                    description=(
                        f"Vessel {vessel.vessel_name} ({vessel.vessel_type}) "
                        f"detected inside protected zone: {zone.zone_name}. "
                        f"Distance from zone centre: {distance:.2f} km. "
                        f"Speed: {vessel.speed_knots} knots."
                    ),
                    detected_at=datetime.now()
                )
                db.add(violation)
                vessel_violations.append(("protected_zone", zone.id, zone.zone_name))
                violations_found += 1
                print(f"   🚨 PROTECTED ZONE: {vessel.vessel_name} in {zone.zone_name} ({distance:.1f}km)")

            # ── Rule 2: AIS Signal Loss ────────────────────────────────────────
            if check_ais_loss(vessel):
                nearest_zone = min(zones, key=lambda z: haversine_distance(
                    vessel.latitude, vessel.longitude, z.latitude, z.longitude
                ))
                violation = FishingViolation(
                    vessel_id=vessel.vessel_id,
                    zone_id=nearest_zone.id,
                    violation_type="ais_loss",
                    description=(
                        f"Vessel {vessel.vessel_name} ({vessel.vessel_type}) "
                        f"AIS transponder OFFLINE near {nearest_zone.zone_name}. "
                        f"Last known position: {vessel.latitude}, {vessel.longitude}. "
                        f"Possible illegal fishing activity."
                    ),
                    detected_at=datetime.now()
                )
                db.add(violation)
                vessel_violations.append(("ais_loss", nearest_zone.id, nearest_zone.zone_name))
                violations_found += 1
                print(f"   📡 AIS LOSS: {vessel.vessel_name} near {nearest_zone.zone_name}")

            # ── Rule 3: Night-time Loitering ──────────────────────────────────
            if check_night_loitering(vessel):
                nearest_zone = min(zones, key=lambda z: haversine_distance(
                    vessel.latitude, vessel.longitude, z.latitude, z.longitude
                ))
                violation = FishingViolation(
                    vessel_id=vessel.vessel_id,
                    zone_id=nearest_zone.id,
                    violation_type="night_loitering",
                    description=(
                        f"Vessel {vessel.vessel_name} ({vessel.vessel_type}) "
                        f"loitering at night near {nearest_zone.zone_name}. "
                        f"Speed: {vessel.speed_knots} knots at {datetime.now().strftime('%H:%M')}. "
                        f"Possible illegal night fishing."
                    ),
                    detected_at=datetime.now()
                )
                db.add(violation)
                vessel_violations.append(("night_loitering", nearest_zone.id, nearest_zone.zone_name))
                violations_found += 1
                print(f"   🌙 NIGHT LOITER: {vessel.vessel_name} near {nearest_zone.zone_name}")

            # Create ONE alert per vessel (combining all violations)
            if vessel_violations:
                primary = vessel_violations[0]
                v_type, zone_id, zone_name = primary

                type_messages = {
                    "protected_zone": f"🚨 PROTECTED ZONE INTRUSION: Vessel {vessel.vessel_name} detected inside {zone_name}. Immediate action required.",
                    "ais_loss": f"📡 AIS SIGNAL LOST: Vessel {vessel.vessel_name} went dark near {zone_name}. Possible illegal fishing.",
                    "night_loitering": f"🌙 NIGHT LOITERING: Vessel {vessel.vessel_name} moving suspiciously slow at night near {zone_name}."
                }

                create_alert(
                    db=db,
                    alert_type="fishing",
                    severity="warning",
                    zone_id=zone_id,
                    message=type_messages.get(v_type, "Fishing violation detected."),
                    target_user="authority"
                )
                alerts_created += 1

            if not vessel_violations:
                print(f"   ✅ OK: {vessel.vessel_name}")

        db.commit()
        print(f"\n{'='*50}")
        print(f"✅ Detection complete!")
        print(f"   Violations found: {violations_found}")
        print(f"   Alerts created: {alerts_created}")
        print(f"   Check: http://localhost:8000/alerts/enforcement")

    finally:
        db.close()


if __name__ == "__main__":
    print("=" * 50)
    print("🚢 OceanSafe Illegal Fishing Detector")
    print("=" * 50)
    run_detection()
