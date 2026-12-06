from typing import Literal
from pydantic import BaseModel, Field, model_validator


class JobPostingExtraction(BaseModel):
    job_title: str = Field(..., min_length=1, description="Role title")
    company: str | None = Field(default=None, description="Hiring company name")
    location: str | None = Field(default=None, description="City/country or remote")
    work_mode: Literal["remote", "hybrid", "onsite", "unknown"] = "unknown"
    salary_min: int | None = Field(default=None, ge=0)
    salary_max: int | None = Field(default=None, ge=0)
    currency: str | None = Field(default=None, max_length=10)
    required_skills: list[str] = Field(default_factory=list)
    visa_sponsorship: Literal["yes", "no", "unknown"] = "unknown"

    @model_validator(mode="after")
    def validate_salary_range(self) -> "JobPostingExtraction":
        if (
            self.salary_min is not None
            and self.salary_max is not None
            and self.salary_min > self.salary_max
        ):
            raise ValueError("salary_min cannot be greater than salary_max")
        return self