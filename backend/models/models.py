from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text
from sqlalchemy.sql import func
from database import Base

class CoastalZone(Base):
    __tablename__ = "coastal_zones"
    id         = Column(Integer, primary_key=True, index=True)
    zone_name  = Column(String, nullable=False)
    district   = Column(String, nullable=False)
    latitude   = Column(Float, nullable=False)
    longitude  = Column(Float, nullable=False)
    is_protected = Column(Boolean, default=False)

class PollutionReading(Base):
    __tablename__ = "pollution_readings"
    id             = Column(Integer, primary_key=True, index=True)
    zone_id        = Column(Integer, nullable=False)
    fecal_coliform = Column(Float)
    turbidity      = Column(Float)
    rainfall_mm    = Column(Float)
    tide_level     = Column(Float)
    current_speed  = Column(Float)
    recorded_at    = Column(DateTime, server_default=func.now())

class PollutionPrediction(Base):
    __tablename__ = "pollution_predictions"
    id           = Column(Integer, primary_key=True, index=True)
    zone_id      = Column(Integer, nullable=False)
    risk_level   = Column(String, nullable=False)
    risk_score   = Column(Float)
    predicted_at = Column(DateTime, server_default=func.now())

class Vessel(Base):
    __tablename__ = "vessels"
    id          = Column(Integer, primary_key=True, index=True)
    vessel_id   = Column(String, nullable=False)
    vessel_name = Column(String)
    vessel_type = Column(String)
    latitude    = Column(Float)
    longitude   = Column(Float)
    speed_knots = Column(Float)
    ais_active  = Column(Boolean, default=True)
    last_seen   = Column(DateTime, server_default=func.now())

class FishingViolation(Base):
    __tablename__ = "fishing_violations"
    id             = Column(Integer, primary_key=True, index=True)
    vessel_id      = Column(String, nullable=False)
    zone_id        = Column(Integer)
    violation_type = Column(String)
    description    = Column(Text)
    detected_at    = Column(DateTime, server_default=func.now())
    is_resolved    = Column(Boolean, default=False)

class SpeciesAdvisory(Base):
    __tablename__ = "species_advisories"
    id           = Column(Integer, primary_key=True, index=True)
    species_name = Column(String, nullable=False)
    season_start = Column(String)
    season_end   = Column(String)
    zone_ids     = Column(String)
    advisory_msg = Column(Text)
    is_active    = Column(Boolean, default=True)

class Alert(Base):
    __tablename__ = "alerts"
    id          = Column(Integer, primary_key=True, index=True)
    alert_type  = Column(String, nullable=False)
    severity    = Column(String, nullable=False)
    zone_id     = Column(Integer, nullable=False)
    message     = Column(Text, nullable=False)
    target_user = Column(String, nullable=False)
    created_at  = Column(DateTime, server_default=func.now())
    is_active   = Column(Boolean, default=True)
