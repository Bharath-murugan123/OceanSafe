"""
SPECIES ADVISORY SERVICE
=========================
Reads seasonal advisory rules from database.
Generates alerts for fishermen about protected marine species.
Uses ONLY static seasonal logic - no real-time animal tracking.

Protected species covered:
  1. Olive Ridley Sea Turtle (Nov - Feb)
  2. Dugong / Sea Cow (Jan - Apr)
  3. Whale Shark (Oct - Mar)

Usage: python services/species_advisor.py
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime
from database import SessionLocal, engine, Base
from models.models import SpeciesAdvisory, CoastalZone
from services.alert_engine import create_alert, deactivate_old_alerts

Base.metadata.create_all(bind=engine)

# Month name to number mapping
MONTH_MAP = {
    "January": 1, "February": 2, "March": 3, "April": 4,
    "May": 5, "June": 6, "July": 7, "August": 8,
    "September": 9, "October": 10, "November": 11, "December": 12
}


def is_season_active(season_start: str, season_end: str) -> bool:
    """
    Check if current month falls within the species migration season.
    Handles seasons that wrap around the year (e.g. Nov to Feb).
    """
    current_month = datetime.now().month
    start = MONTH_MAP.get(season_start, 1)
    end = MONTH_MAP.get(season_end, 12)

    if start <= end:
        # Normal season: e.g. March to June
        return start <= current_month <= end
    else:
        # Wrap-around season: e.g. November to February
        return current_month >= start or current_month <= end


def generate_species_alerts():
    """
    Check all species advisories and generate alerts
    for any species currently in migration season.
    """
    db = SessionLocal()

    try:
        advisories = db.query(SpeciesAdvisory).filter(
            SpeciesAdvisory.is_active == True
        ).all()

        zones = db.query(CoastalZone).all()
        zone_map = {z.id: z for z in zones}

        if not advisories:
            print("❌ No advisories found! Run seed_data.py first.")
            return

        print(f"🐢 Checking {len(advisories)} species advisories...")
        print(f"   Current month: {datetime.now().strftime('%B')}")
        print()

        alerts_created = 0
        active_seasons = 0

        for advisory in advisories:
            season_active = is_season_active(
                advisory.season_start,
                advisory.season_end
            )

            status = "🟢 ACTIVE SEASON" if season_active else "⚪ OFF SEASON"
            print(f"   {status}: {advisory.species_name}")
            print(f"            Season: {advisory.season_start} - {advisory.season_end}")

            if not season_active:
                continue

            active_seasons += 1

            # Get the zones this advisory applies to
            zone_ids = [int(z.strip()) for z in advisory.zone_ids.split(",")]

            for zone_id in zone_ids:
                zone = zone_map.get(zone_id)
                if not zone:
                    continue

                # Deactivate old species alerts for this zone
                deactivate_old_alerts(db, "species", zone_id)

                # Create fresh alert
                message = (
                    f"⚠️ SPECIES ADVISORY: {advisory.species_name} migration season "
                    f"({advisory.season_start} - {advisory.season_end}) is ACTIVE near "
                    f"{zone.zone_name}, {zone.district}. "
                    f"{advisory.advisory_msg}"
                )

                create_alert(
                    db=db,
                    alert_type="species",
                    severity="warning",
                    zone_id=zone_id,
                    message=message,
                    target_user="fisherman"
                )
                alerts_created += 1
                print(f"            → Alert created for Zone {zone_id}: {zone.zone_name}")

        db.commit()
        print(f"\n{'='*50}")
        print(f"✅ Species advisory complete!")
        print(f"   Active seasons: {active_seasons}")
        print(f"   Alerts created: {alerts_created}")
        print(f"   Check: http://localhost:8000/alerts/fishermen")

    finally:
        db.close()


if __name__ == "__main__":
    print("=" * 50)
    print("🐢 OceanSafe Species Advisory Engine")
    print("=" * 50)
    generate_species_alerts()
