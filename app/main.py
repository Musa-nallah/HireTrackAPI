
from fastapi import FastAPI

from app.database import Base, engine
from app.routers import auth, jobs, applications


# Create database tables
Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="HireTrack API",
    description=(
        "A recruitment and applicant tracking backend "
        "for candidates and employers."
    ),
    version="1.0.0"
)


# Register API routers
app.include_router(auth.router)
app.include_router(jobs.router)
app.include_router(applications.router)


@app.get("/", tags=["General"])
def home():
    return {
        "message": "Welcome to HireTrack API",
        "status": "Online",
        "version": "1.0.0"
    }


@app.get("/health", tags=["General"])
def health_check():
    return {
        "status": "healthy",
        "service": "HireTrack API"
    }
