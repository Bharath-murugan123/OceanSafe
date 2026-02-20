"""
MOCK AIS VESSEL DATA GENERATOR
================================
Simulates AIS (Automatic Identification System) vessel tracking data.
Creates realistic vessel positions around Tamil Nadu coast.
Some vessels deliberately violate rules for detection testing.

Usage: python mock_data/ais_generator.py
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import random
from datetime import datetime, timedelta
from database import SessionLocal, engine, Base
from models.models import Vessel, CoastalZone

Base.metadata.create_all(bind=engine)

# Tamil Nadu coast vessel types
VESSEL_TYPES = ["trawler", "mechanized_boat", "cargo", "unknown", "foreign_trawler"]

VESSEL_NAMES = [
    "TN-MDU-001", "TN-CHN-045", "TN-NGP-112", "TN-TUT-078",
    "TN-RAM-033", "FOREIGN-VX9", "TN-CDL-201", "UNKNOWN-887",
    "TN-KNY-056", "TN-CHN-099", "NIGHT-CRAWLER-1", "TN-MDU-444"
]


def generate_vessels():
    """Generate mock vessel data with some rule violators."""
    db = SessionLocal()

    try:
        # Clear old vessel data
        db.query(Vessel).delete()
        db.commit()

        zones = db.query(CoastalZone).all()
        if not zones:
            print("❌ No zones found! Run seed_data.py first.")
            return

        protected_zones = [z for z in zones if z.is_protected]
        vessels_created = 0

        for i, name in enumerate(VESSEL_NAMES):
            # Decide vessel behavior
            behavior = random.choice([
                "normal",           # Safe vessel
                "normal",           # Safe vessel (more common)
                "normal",           # Safe vessel
                "protected_zone",   # Intrusion into protected zone
                "ais_loss",         # Suspicious AIS signal loss
                "night_loiter"      # Loitering at night
            ])

            # Pick a zone to place the vessel
            if behavior == "protected_zone" and protected_zones:
                zone = random.choice(protected_zones)
                # Place vessel INSIDE the protected zone
                lat = zone.latitude + random.uniform(-0.05, 0.05)
                lon = zone.longitude + random.uniform(-0.05, 0.05)
                ais_active = True
                speed = random.uniform(0.5, 3.0)  # Slow = fishing
            elif behavior == "ais_loss":
                zone = random.choice(zones)
                lat = zone.latitude + random.uniform(-0.2, 0.2)
                lon = zone.longitude + random.uniform(-0.2, 0.2)
                ais_active = False  # AIS turned off = suspicious!
                speed = 0.0
            elif behavior == "night_loiter":
                zone = random.choice(zones)
                lat = zone.latitude + random.uniform(-0.1, 0.1)
                lon = zone.longitude + random.uniform(-0.1, 0.1)
                ais_active = True
                speed = random.uniform(0.1, 1.0)  # Very slow = loitering
            else:
                # Normal vessel - safe location
                zone = random.choice(zones)
                lat = zone.latitude + random.uniform(-0.5, 0.5)
                lon = zone.longitude + random.uniform(-0.5, 0.5)
                ais_active = True
                speed = random.uniform(3.0, 12.0)  # Normal speed

            vessel_type = "foreign_trawler" if "FOREIGN" in name else random.choice(VESSEL_TYPES)

            vessel = Vessel(
                vessel_id=f"AIS-{1000 + i}",
                vessel_name=name,
                vessel_type=vessel_type,
                latitude=round(lat, 4),
                longitude=round(lon, 4),
                speed_knots=round(speed, 1),
                ais_active=ais_active,
                last_seen=datetime.now() - timedelta(minutes=random.randint(0, 120))
            )
            db.add(vessel)
            vessels_created += 1

        db.commit()
        print(f"✅ Generated {vessels_created} vessels")
        print(f"   Some vessels have violations built in for detection testing!")

    finally:
        db.close()


if __name__ == "__main__":
    print("🚢 Generating mock AIS vessel data...")
    generate_vessels()
    print("✅ Done! Now run: python services/fishing_detector.py")
