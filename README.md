# Structured AI Extractor

Extracts structured job-posting data into a validated Pydantic v2 schema using the Google GenAI SDK with exponential backoff retries on transient API errors.

## Project Structure

- `src/structured_ai_extractor/schemas.py` — Pydantic v2 output model (`JobPostingExtraction`) and salary range validation.
- `src/structured_ai_extractor/extractor.py` — Gemini extraction function with retry logic (`429`, `5xx`).
- `tests/test_extractor.py` — Mocked unit tests (zero API calls required).
- `examples/sample_run.py` — Sample extraction script for a Dubai role.

## Setup
Create and activate a virtual environment, then install dependencies:

bash
python -m venv .venv
.venv\Scripts\activate.bat
pip install pydantic google-genai pytest

## Run Unit Tests (Zero API Cost)
bash
set PYTHONPATH=src
python -m pytest


## Run Live Sample
Get a free-tier key from Google AI Studio without linking a billing account, set your environment variables, and run the sample script:
bash
set GEMINI_API_KEY=your_api_key_here
set GEMINI_MODEL=gemini-3.5-flash-lite
set PYTHONPATH=src
python examples\sample_run.py