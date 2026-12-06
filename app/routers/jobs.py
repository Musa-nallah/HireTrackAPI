
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Job, User
from app.schemas import JobCreate, JobResponse
from app.dependencies import get_current_user, require_role


router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.post("/", response_model=JobResponse, status_code=201)
def create_job(
    job_data: JobCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("employer"))
):
    if (
        job_data.salary_min is not None
        and job_data.salary_max is not None
        and job_data.salary_min > job_data.salary_max
    ):
        raise HTTPException(
            status_code=400,
            detail="Minimum salary cannot exceed maximum salary"
        )

    new_job = Job(
        **job_data.model_dump(),
        employer_id=current_user.id
    )

    db.add(new_job)
    db.commit()
    db.refresh(new_job)

    return new_job


@router.get("/", response_model=list[JobResponse])
def list_jobs(
    search: str | None = None,
    location: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    query = db.query(Job).filter(Job.is_open.is_(True))

    if search:
        query = query.filter(Job.title.ilike(f"%{search}%"))

    if location:
        query = query.filter(Job.location.ilike(f"%{location}%"))

    return query.order_by(
        Job.created_at.desc()
    ).offset(
        (page - 1) * limit
    ).limit(limit).all()


@router.get("/{job_id}", response_model=JobResponse)
def get_job(
    job_id: int,
    db: Session = Depends(get_db)
):
    job = db.query(Job).filter(Job.id == job_id).first()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    return job


@router.patch("/{job_id}/close")
def close_job(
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

    job.is_open = False
    db.commit()

    return {"message": "Job successfully closed"}
