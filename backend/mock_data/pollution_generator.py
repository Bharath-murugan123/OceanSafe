"""
MOCK POLLUTION DATA GENERATOR
==============================
Simulates CPCB + IMD + INCOIS sensor data for Tamil Nadu coastal zones.
Run this to fill the database with realistic pollution readings.

Usage: python mock_data/pollution_generator.py
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import random
from datetime import datetime, timedelta
from database import SessionLocal, engine, Base
from models.models import PollutionReading, CoastalZone

Base.metadata.create_all(bind=engine)

def generate_pollution_readings(days: int = 30):
    """
    Generate realistic pollution readings for all coastal zones.
    Creates 'days' worth of historical data for ML training.
    """
    db = SessionLocal()

    try:
        zones = db.query(CoastalZone).all()
        if not zones:
            print("❌ No coastal zones found! Run seed_data.py first.")
            return

        readings_created = 0
        now = datetime.now()

        for day in range(days):
            date = now - timedelta(days=day)

            for zone in zones:
                # Simulate realistic conditions based on zone type
                # Protected zones near river mouths have higher pollution risk
                base_fecal = 200 if zone.is_protected else 100

                # Simulate heavy rainfall days (30% chance)
                heavy_rain = random.random() < 0.3
                rainfall = random.uniform(50, 150) if heavy_rain else random.uniform(0, 20)

                # After heavy rain, fecal coliform spikes (sewage runoff)
                rain_multiplier = random.uniform(3, 8) if heavy_rain else random.uniform(0.5, 1.5)
                fecal_coliform = base_fecal * rain_multiplier + random.uniform(-50, 50)
                fecal_coliform = max(0, fecal_coliform)

                # Turbidity increases with rainfall and near river mouths
                turbidity = random.uniform(5, 30) + (rainfall * 0.5) + random.uniform(-5, 5)
                turbidity = max(0, turbidity)

                # Tide and current (natural variation)
                tide_level = random.uniform(0.5, 3.5)
                current_speed = random.uniform(0.2, 3.0)

                reading = PollutionReading(
                    zone_id=zone.id,
                    fecal_coliform=round(fecal_coliform, 2),
                    turbidity=round(turbidity, 2),
                    rainfall_mm=round(rainfall, 2),
                    tide_level=round(tide_level, 2),
                    current_speed=round(current_speed, 2),
                    recorded_at=date
                )
                db.add(reading)
                readings_created += 1

        db.commit()
        print(f"✅ Generated {readings_created} pollution readings for {days} days")
        print(f"   Covering {len(zones)} coastal zones")
        print(f"   Ready for ML training!")

    finally:
        db.close()

if __name__ == "__main__":
    print("🌊 Generating mock pollution sensor data...")
    generate_pollution_readings(days=30)
    print("✅ Done! Now run the ML pipeline: python ml/pollution_model.py")