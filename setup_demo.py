from app.database import SessionLocal
from app.models import User, Job
from app.security import hash_password

db = SessionLocal()

try:
    email = "jane.recruiter@example.com"
    password = "Recruiter123!"

    employer = db.query(User).filter(User.email == email).first()

    if not employer:
        employer = User(
            full_name="Jane Recruiter",
            email=email,
            hashed_password=hash_password(password),
            role="employer"
        )
        db.add(employer)
        db.commit()
        db.refresh(employer)

    job = db.query(Job).filter(
        Job.title == "Junior Python Backend Developer",
        Job.employer_id == employer.id
    ).first()

    if not job:
        job = Job(
            title="Junior Python Backend Developer",
            description="We need a Python developer skilled in FastAPI, REST APIs, SQL and Git.",
            location="Lagos, Nigeria",
            employment_type="Full-time",
            salary_min=150000,
            salary_max=250000,
            employer_id=employer.id
        )
        db.add(job)
        db.commit()
        db.refresh(job)

    print("Demo employer and job are ready.")
    print("Employer:", email)
    print("Job:", job.title)

finally:
    db.close()
