import json
from types import SimpleNamespace
from unittest.mock import MagicMock, patch
import pytest
from pydantic import ValidationError
from google.genai.errors import APIError
from structured_ai_extractor.extractor import extract_job_posting
from structured_ai_extractor.schemas import JobPostingExtraction


def test_salary_range_validation_rejects_inverted_bounds():
    with pytest.raises(ValidationError):
        JobPostingExtraction(
            job_title="AI Engineer",
            salary_min=25000,
            salary_max=18000,
            currency="AED",
        )


def test_extract_job_posting_parses_mocked_response():
    payload = {
        "job_title": "AI Automation Engineer",
        "company": "Dubai Tech Labs",
        "location": "Dubai, UAE",
        "work_mode": "hybrid",
        "salary_min": 22000,
        "salary_max": 30000,
        "currency": "AED",
        "required_skills": ["Python", "LLM APIs", "SQL"],
        "visa_sponsorship": "yes",
    }
    mock_client = MagicMock()
    mock_client.models.generate_content.return_value = SimpleNamespace(
        text=json.dumps(payload)
    )

    with patch("structured_ai_extractor.extractor.genai.Client", return_value=mock_client):
        result = extract_job_posting(
            posting_text="Hybrid AI Automation Engineer in Dubai, 22k-30k AED, visa sponsored.",
            api_key="test-key",
        )

    assert result.job_title == "AI Automation Engineer"
    assert result.visa_sponsorship == "yes"
    assert result.salary_min == 22000


def test_extract_job_posting_retries_rate_limit():
    valid_payload = json.dumps(
        {
            "job_title": "Data Engineer",
            "company": None,
            "location": "Dubai, UAE",
            "work_mode": "onsite",
            "salary_min": None,
            "salary_max": None,
            "currency": None,
            "required_skills": ["BigQuery", "Python"],
            "visa_sponsorship": "unknown",
        }
    )
    rate_limit_err = APIError(429, {"error": {"message": "Rate limit", "status": "RESOURCE_EXHAUSTED"}})

    mock_client = MagicMock()
    mock_client.models.generate_content.side_effect = [
        rate_limit_err,
        SimpleNamespace(text=valid_payload),
    ]

    with (
        patch("structured_ai_extractor.extractor.genai.Client", return_value=mock_client),
        patch("structured_ai_extractor.extractor.time.sleep") as mock_sleep,
    ):
        result = extract_job_posting(
            posting_text="Onsite Data Engineer in Dubai using BigQuery and Python.",
            api_key="test-key",
            base_delay=0.01,
        )

    assert result.job_title == "Data Engineer"
    assert mock_client.models.generate_content.call_count == 2
    mock_sleep.assert_called_once()