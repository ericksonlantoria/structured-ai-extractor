import os
import time
from google import genai
from google.genai import types
from google.genai.errors import APIError
from structured_ai_extractor.schemas import JobPostingExtraction


SYSTEM_INSTRUCTION = (
    "Extract structured fields from the job posting text. "
    "Use null when a field is not stated, and use 'unknown' when work_mode "
    "or visa_sponsorship is unclear."
)


def extract_job_posting(
    posting_text: str,
    model: str | None = None,
    api_key: str | None = None,
    max_retries: int = 3,
    base_delay: float = 1.0,
) -> JobPostingExtraction:
    resolved_key = api_key or os.getenv("GEMINI_API_KEY")
    if not resolved_key:
        raise ValueError("GEMINI_API_KEY is not set.")

    resolved_model = model or os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    client = genai.Client(api_key=resolved_key)

    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=resolved_model,
                contents=posting_text,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    response_mime_type="application/json",
                    response_schema=JobPostingExtraction,
                    temperature=0.0,
                ),
            )
            if not response.text:
                raise RuntimeError("Model returned an empty response.")
            return JobPostingExtraction.model_validate_json(response.text)
        except APIError as exc:
            is_last = attempt == max_retries - 1
            if exc.code in (429, 500, 502, 503, 504) and not is_last:
                time.sleep(base_delay * (2**attempt))
                continue
            raise