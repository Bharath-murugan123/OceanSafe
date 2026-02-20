"""
POLLUTION ML MODEL
==================
Trains a Random Forest model on pollution readings.
Predicts SAFE or RISKY for each coastal zone.
Saves predictions to database and creates alerts.

Usage: python ml/pollution_model.py
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
from datetime import datetime
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from database import SessionLocal, engine, Base
from models.models import PollutionReading, PollutionPrediction, CoastalZone
from services.alert_engine import create_alert, deactivate_old_alerts

Base.metadata.create_all(bind=engine)

# ── Risk Thresholds (based on Indian coastal water standards) ─────────────────
FECAL_THRESHOLD    = 500   # MPN/100ml - above this = risky
TURBIDITY_THRESHOLD = 50   # NTU - above this = risky
RAINFALL_THRESHOLD  = 40   # mm - above this = high runoff risk


def label_reading(fecal, turbidity, rainfall):
    """
    Rule-based labeling for training data.
    Returns 1 (RISKY) or 0 (SAFE)
    """
    if fecal > FECAL_THRESHOLD:
        return 1
    if turbidity > TURBIDITY_THRESHOLD:
        return 1
    if rainfall > RAINFALL_THRESHOLD and fecal > 200:
        return 1
    return 0


def train_model(db):
    """Train Random Forest on stored pollution readings."""
    readings = db.query(PollutionReading).all()

    if len(readings) < 10:
        print("❌ Not enough data to train! Run pollution_generator.py first.")
        return None, None

    # Build feature matrix
    X = []
    y = []

    for r in readings:
        features = [
            r.fecal_coliform,
            r.turbidity,
            r.rainfall_mm,
            r.tide_level,
            r.current_speed
        ]
        label = label_reading(r.fecal_coliform, r.turbidity, r.rainfall_mm)
        X.append(features)
        y.append(label)

    X = np.array(X)
    y = np.array(y)

    # Scale features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y, test_size=0.2, random_state=42
    )

    # Train Random Forest
    model = RandomForestClassifier(
        n_estimators=100,
        random_state=42,
        max_depth=5
    )
    model.fit(X_train, y_train)

    # Check accuracy
    accuracy = model.score(X_test, y_test)
    print(f"✅ Model trained! Accuracy: {accuracy:.1%}")
    print(f"   Training samples: {len(X_train)}")
    print(f"   Test samples: {len(X_test)}")

    return model, scaler


def get_latest_readings(db):
    """Get the most recent reading for each zone."""
    zones = db.query(CoastalZone).all()
    latest = {}

    for zone in zones:
        reading = (
            db.query(PollutionReading)
            .filter(PollutionReading.zone_id == zone.id)
            .order_by(PollutionReading.recorded_at.desc())
            .first()
        )
        if reading:
            latest[zone.id] = reading

    return latest, zones


def run_predictions(model, scaler, db):
    """Run predictions for all zones and save to database."""
    latest_readings, zones = get_latest_readings(db)

    if not latest_readings:
        print("❌ No readings found! Run pollution_generator.py first.")
        return

    predictions_made = 0
    alerts_created = 0

    zone_map = {z.id: z for z in zones}

    for zone_id, reading in latest_readings.items():
        zone = zone_map.get(zone_id)
        if not zone:
            continue

        # Prepare features for prediction
        features = np.array([[
            reading.fecal_coliform,
            reading.turbidity,
            reading.rainfall_mm,
            reading.tide_level,
            reading.current_speed
        ]])

        features_scaled = scaler.transform(features)

        # Predict
        prediction = model.predict(features_scaled)[0]
        probability = model.predict_proba(features_scaled)[0]
        risk_score = float(probability[1])  # probability of being RISKY
        risk_level = "risky" if prediction == 1 else "safe"

        # Save prediction to database
        pred = PollutionPrediction(
            zone_id=zone_id,
            risk_level=risk_level,
            risk_score=round(risk_score, 3),
            predicted_at=datetime.now()
        )
        db.add(pred)
        predictions_made += 1

        # Deactivate old alerts for this zone
        deactivate_old_alerts(db, "pollution", zone_id)

        # Create alert based on prediction
        if risk_level == "risky":
            severity = "risky"
            message = (
                f"🚨 HIGH RISK: {zone.zone_name} ({zone.district}) - "
                f"Pollution detected! Fecal bacteria: {reading.fecal_coliform:.0f} MPN/100ml, "
                f"Turbidity: {reading.turbidity:.1f} NTU, "
                f"Rainfall: {reading.rainfall_mm:.1f}mm. "
                f"DO NOT fish in this area today. Risk score: {risk_score:.0%}"
            )
            target = "both"
        else:
            severity = "safe"
            message = (
                f"✅ SAFE: {zone.zone_name} ({zone.district}) - "
                f"Water quality is good. "
                f"Fecal bacteria: {reading.fecal_coliform:.0f} MPN/100ml, "
                f"Turbidity: {reading.turbidity:.1f} NTU. "
                f"Safe to fish today. Risk score: {risk_score:.0%}"
            )
            target = "fisherman"

        create_alert(
            db=db,
            alert_type="pollution",
            severity=severity,
            zone_id=zone_id,
            message=message,
            target_user=target
        )
        alerts_created += 1

        status_icon = "🚨" if risk_level == "risky" else "✅"
        print(f"   {status_icon} Zone {zone_id} ({zone.zone_name}): {risk_level.upper()} (score: {risk_score:.0%})")

    db.commit()
    print(f"\n✅ Predictions complete!")
    print(f"   Zones predicted: {predictions_made}")
    print(f"   Alerts created: {alerts_created}")


def run_full_pipeline():
    """Run the complete ML pipeline: train → predict → alert."""
    print("=" * 50)
    print("🤖 OceanSafe Pollution ML Pipeline")
    print("=" * 50)

    db = SessionLocal()
    try:
        print("\n📊 Step 1: Training Random Forest model...")
        model, scaler = train_model(db)

        if model is None:
            return

        print("\n🔮 Step 2: Running predictions for all zones...")
        run_predictions(model, scaler, db)

        print("\n📡 Step 3: Alerts saved to database!")
        print("   Check: http://localhost:8000/alerts/fishermen")
        print("=" * 50)

    finally:
        db.close()


if __name__ == "__main__":
    run_full_pipeline()
