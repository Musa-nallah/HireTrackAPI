# HireTrackAPI

A recruitment and applicant tracking REST API built with Python and FastAPI.

## Features

- Candidate and employer registration
- JWT authentication
- Argon2 password hashing
- Role-based access control
- Job creation and listing
- Candidate job applications
- Employer application management
- Application status updates
- Automated workflow and security tests

## Technology Stack

- Python
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- PyJWT
- Argon2
- Pytest

## Installation

Clone the repository:

    git clone https://github.com/Musa-nallah/HireTrackAPI.git

Enter the project directory:

    cd HireTrackAPI

Create a virtual environment:

    python -m venv .venv

Activate on Windows:

    .venv\Scripts\Activate.ps1

Install dependencies:

    pip install -r requirements.txt

## Run the API

    python -m uvicorn app.main:app --reload

API: http://127.0.0.1:8000

Documentation: http://127.0.0.1:8000/docs

## Run Tests

    python -m pytest tests/ -v -s

## Main Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /auth/register | Register user |
| POST | /auth/login | User login |
| GET | /jobs/ | List jobs |
| POST | /jobs/ | Create job |
| POST | /applications/ | Apply for job |
| GET | /applications/my-applications | View applications |
| PATCH | /applications/{application_id}/status | Update application status |

## Author

Musa-nallah

GitHub: https://github.com/Musa-nallah
