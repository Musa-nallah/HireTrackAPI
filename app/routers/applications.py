
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Application, Job, User
from app.schemas import (
    ApplicationCreate,
    ApplicationResponse,
    ApplicationStatusUpdate,
)
from app.dependencies import require_role


router = APIRouter(prefix="/applications", tags=["Applications"])


@router.post("/", response_model=ApplicationResponse, status_code=201)
def apply_for_job(
    application_data: ApplicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("candidate"))
):
    job = db.query(Job).filter(
        Job.id == application_data.job_id,
        Job.is_open.is_(True)
    ).first()

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found or no longer accepting applications"
        )

    existing_application = db.query(Application).filter(
        Application.candidate_id == current_user.id,
        Application.job_id == job.id
    ).first()

    if existing_application:
        raise HTTPException(
            status_code=409,
            detail="You have already applied for this job"
        )

    application = Application(
        candidate_id=current_user.id,
        job_id=job.id,
        cover_letter=application_data.cover_letter
    )

    db.add(application)
    db.commit()
    db.refresh(application)

    return application


@router.get("/my-applications", response_model=list[ApplicationResponse])
def get_my_applications(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("candidate"))
):
    return db.query(Application).filter(
        Application.candidate_id == current_user.id
    ).order_by(Application.created_at.desc()).all()


@router.get("/job/{job_id}", response_model=list[ApplicationResponse])
def get_job_applications(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("employer"))
):
    job = db.query(Job).filter(
        Job.id == job_id,
        Job.employer_id == current_user.id
    ).first()

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found or you do not own this job"
        )

    return db.query(Application).filter(
        Application.job_id == job_id
    ).order_by(Application.created_at.desc()).all()


@router.patch("/{application_id}/status", response_model=ApplicationResponse)
def update_application_status(
    application_id: int,
    status_data: ApplicationStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("employer"))
):
    application = db.query(Application).join(Job).filter(
        Application.id == application_id,
        Job.employer_id == current_user.id
    ).first()

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Application not found or you do not own its job"
        )

    application.status = status_data.status

    db.commit()
    db.refresh(application)

    return application
