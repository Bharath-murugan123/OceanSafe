"""
DAILY SCHEDULER
===============
Runs the pollution ML pipeline automatically every day at 4:00 AM.
This simulates the real-world scenario where fishermen get alerts
before they leave for sea in the early morning.

Usage: python scheduler.py
(Run this in a separate terminal - it runs forever)
"""
import sys
import os
import time
from datetime import datetime

def run_daily_pipeline():
    """Run the complete data generation + ML prediction pipeline."""
    print(f"\n⏰ [{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Running daily pipeline...")

    # Step 1: Generate fresh mock data
    from mock_data.pollution_generator import generate_pollution_readings
    generate_pollution_readings(days=1)  # Generate today's data

    # Step 2: Run ML predictions
    from database import SessionLocal
    from ml.pollution_model import train_model, run_predictions

    db = SessionLocal()
    try:
        model, scaler = train_model(db)
        if model:
            run_predictions(model, scaler, db)
            print(f"✅ Daily pipeline complete! Alerts updated.")
    finally:
        db.close()


def start_scheduler():
    """
    Simple scheduler - checks every minute if it's 4:00 AM.
    For demo purposes, also runs immediately when started.
    """
    print("⏰ OceanSafe Daily Scheduler Started!")
    print("   Will run ML pipeline every day at 4:00 AM")
    print("   Running once now for demo purposes...")
    print("   Press Ctrl+C to stop\n")

    # Run immediately for demo
    run_daily_pipeline()

    while True:
        now = datetime.now()
        # Check if it's 4:00 AM (hour=4, minute=0)
        if now.hour == 4 and now.minute == 0:
            run_daily_pipeline()
            time.sleep(60)  # Wait 60 seconds to avoid running twice
        else:
            # Check every 30 seconds
            time.sleep(30)


if __name__ == "__main__":
    start_scheduler()
