from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from routes import alerts, pollution, fishing, species

# Create all database tables automatically
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="OceanSafe API",
    description="Ocean Risk Alert System for Tamil Nadu Fishermen",
    version="1.0.0"
)

# Allow React Native app and React dashboard to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register all route modules
app.include_router(alerts.router, prefix="/alerts", tags=["Alerts"])
app.include_router(pollution.router, prefix="/pollution", tags=["Pollution"])
app.include_router(fishing.router, prefix="/fishing", tags=["Fishing"])
app.include_router(species.router, prefix="/species", tags=["Species"])

@app.get("/")
def root():
    return {"message": "OceanSafe API is running!", "status": "OK"}

@app.get("/health")
def health():
    return {"status": "healthy", "system": "OceanSafe v1.0"}