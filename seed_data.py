"""
SEED DATA SCRIPT
================
Run this ONCE after starting the backend.
It adds Tamil Nadu coastal zones and species advisories to the database.

Usage: python seed_data.py
"""
from database import SessionLocal, engine, Base
from models.models import CoastalZone, SpeciesAdvisory, Alert

# Create tables if not exist
Base.metadata.create_all(bind=engine)

db = SessionLocal()

# ── Coastal Zones along Tamil Nadu Coast ──────────────────────────────────────
zones = [
    CoastalZone(id=1, zone_name="Chennai Harbour",        district="Chennai",       latitude=13.0827, longitude=80.2707, is_protected=False),
    CoastalZone(id=2, zone_name="Ennore Creek",           district="Chennai",       latitude=13.2154, longitude=80.3139, is_protected=True),
    CoastalZone(id=3, zone_name="Mahabalipuram Coast",    district="Chengalpattu", latitude=12.6269, longitude=80.1927, is_protected=False),
    CoastalZone(id=4, zone_name="Cuddalore Harbour",      district="Cuddalore",    latitude=11.7480, longitude=79.7714, is_protected=False),
    CoastalZone(id=5, zone_name="Parangipettai Zone",     district="Cuddalore",    latitude=11.4941, longitude=79.7645, is_protected=True),
    CoastalZone(id=6, zone_name="Nagapattinam Harbour",   district="Nagapattinam", latitude=10.7672, longitude=79.8449, is_protected=False),
    CoastalZone(id=7, zone_name="Point Calimere Wildlife",district="Nagapattinam", latitude=10.3000, longitude=79.8500, is_protected=True),
    CoastalZone(id=8, zone_name="Rameswaram Coast",       district="Ramanathapuram",latitude=9.2876, longitude=79.3129, is_protected=False),
    CoastalZone(id=9, zone_name="Tuticorin Harbour",      district="Thoothukudi",  latitude=8.7642,  longitude=78.1348, is_protected=False),
    CoastalZone(id=10,zone_name="Kanyakumari Cape",       district="Kanyakumari",  latitude=8.0883,  longitude=77.5385, is_protected=False),
]

# ── Species Advisories (Seasonal) ─────────────────────────────────────────────
advisories = [
    SpeciesAdvisory(
        species_name="Olive Ridley Sea Turtle",
        season_start="November",
        season_end="February",
        zone_ids="7,8,10",
        advisory_msg="WARNING: Olive Ridley Turtles nesting season. Avoid trawling near shore in zones 7, 8, 10. Use Turtle Excluder Devices (TED). Accidental catch must be released immediately.",
        is_active=True
    ),
    SpeciesAdvisory(
        species_name="Dugong (Sea Cow)",
        season_start="January",
        season_end="April",
        zone_ids="7,8",
        advisory_msg="ADVISORY: Dugong migration active in Gulf of Mannar. Slow vessel speed near seagrass beds. Report any sighting to Forest Department.",
        is_active=True
    ),
    SpeciesAdvisory(
        species_name="Whale Shark",
        season_start="October",
        season_end="March",
        zone_ids="9,10",
        advisory_msg="ADVISORY: Whale Shark season. These fish are protected under Wildlife Protection Act. Do NOT catch or harm. Report sightings to Coast Guard.",
        is_active=True
    ),
]

# Only insert if tables are empty
if db.query(CoastalZone).count() == 0:
    db.add_all(zones)
    db.commit()
    print(f"✅ Added {len(zones)} coastal zones")
else:
    print("ℹ️  Zones already exist, skipping.")

if db.query(SpeciesAdvisory).count() == 0:
    db.add_all(advisories)
    db.commit()
    print(f"✅ Added {len(advisories)} species advisories")
else:
    print("ℹ️  Advisories already exist, skipping.")

# Add one sample alert to verify the system works
sample_alert = Alert(
    alert_type="pollution",
    severity="risky",
    zone_id=1,
    message="HIGH RISK: Post-rainfall contamination detected near Chennai Harbour. Fecal coliform levels exceed safe limits. Avoid fishing in Zone 1 today.",
    target_user="fisherman",
    is_active=True
)
db.add(sample_alert)
db.commit()
print("✅ Added 1 sample alert to verify system")

db.close()
print("\n🌊 OceanSafe database seeded successfully!")
print("   Run: uvicorn main:app --reload")
print("   Then open: http://localhost:8000/alerts/fishermen")
