
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional


class UserRegister(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(min_length=8)
    role: str = "candidate"


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    role: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class JobCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=20)
    location: str
    employment_type: str
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None


class JobResponse(BaseModel):
    id: int
    title: str
    description: str
    location: str
    employment_type: str
    salary_min: Optional[int]
    salary_max: Optional[int]
    is_open: bool
    employer_id: int

    model_config = ConfigDict(from_attributes=True)


class ApplicationCreate(BaseModel):
    job_id: int
    cover_letter: Optional[str] = None


class ApplicationStatusUpdate(BaseModel):
    status: str = Field(
        pattern="^(submitted|reviewing|shortlisted|rejected|accepted)$"
    )


class ApplicationResponse(BaseModel):
    id: int
    candidate_id: int
    job_id: int
    cover_letter: Optional[str]
    resume_filename: Optional[str]
    status: str

    model_config = ConfigDict(from_attributes=True)
