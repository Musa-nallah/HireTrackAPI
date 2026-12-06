
from uuid import uuid4

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def register_user(role):
    unique_id = uuid4().hex[:8]

    user_data = {
        "full_name": f"Test {role.title()}",
        "email": f"{role}_{unique_id}@example.com",
        "password": "TestPassword123!",
        "role": role,
    }

    response = client.post("/auth/register", json=user_data)
    assert response.status_code == 201, response.text

    return user_data


def login_user(user):
    response = client.post(
        "/auth/login",
        json={
            "email": user["email"],
            "password": user["password"],
        },
    )

    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def test_complete_recruitment_workflow():
    # 1. Register an employer and candidate
    employer = register_user("employer")
    candidate = register_user("candidate")

    # 2. Log in both users
    employer_token = login_user(employer)
    candidate_token = login_user(candidate)

    # 3. Employer creates a job
    job_response = client.post(
        "/jobs/",
        headers={"Authorization": f"Bearer {employer_token}"},
        json={
            "title": "Python Backend Developer",
            "description": "Develop APIs using Python and FastAPI.",
            "location": "Lagos, Nigeria",
            "employment_type": "Full-time",
            "salary_min": 150000,
            "salary_max": 250000,
        },
    )

    assert job_response.status_code == 201, job_response.text
    job_id = job_response.json()["id"]

    # 4. Candidate applies for the job
    application_response = client.post(
        "/applications/",
        headers={"Authorization": f"Bearer {candidate_token}"},
        json={
            "job_id": job_id,
            "cover_letter": "I am interested in this position.",
        },
    )

    assert application_response.status_code == 201, application_response.text

    # 5. Employer views applications for the job
    applications_response = client.get(
        f"/applications/job/{job_id}",
        headers={"Authorization": f"Bearer {employer_token}"},
    )

    assert applications_response.status_code == 200
    assert len(applications_response.json()) >= 1

    # 6. Employer shortlists the candidate
    application_id = application_response.json()["id"]

    status_response = client.patch(
        f"/applications/{application_id}/status",
        headers={"Authorization": f"Bearer {employer_token}"},
        json={"status": "shortlisted"},
    )

    assert status_response.status_code == 200, status_response.text
    assert status_response.json()["status"] == "shortlisted"

    print("Candidate successfully shortlisted!")

    # 7. Candidate must not be allowed to create a job
    candidate_job_response = client.post(
        "/jobs/",
        headers={"Authorization": f"Bearer {candidate_token}"},
        json={
            "title": "Unauthorized Job",
            "description": "This should be rejected.",
            "location": "Lagos",
            "employment_type": "Full-time",
            "salary_min": 100000,
            "salary_max": 200000,
        },
    )

    assert candidate_job_response.status_code == 403

    # 8. Employer must not be allowed to apply for a job
    employer_application_response = client.post(
        "/applications/",
        headers={"Authorization": f"Bearer {employer_token}"},
        json={
            "job_id": job_id,
            "cover_letter": "Unauthorized application.",
        },
    )

    assert employer_application_response.status_code == 403

    print("Security checks passed!")



    print("Recruitment workflow completed successfully!")
