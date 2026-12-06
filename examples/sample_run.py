import os
from structured_ai_extractor.extractor import extract_job_posting

SAMPLE_POSTING = """
Senior AI & Automation Engineer - Dubai, UAE (Hybrid)
Compensation: 24,000 - 32,000 AED per month.
Company visa sponsorship available for qualified candidates.
Requirements: Python, LLM APIs, SQL, BigQuery, workflow automation.
"""


def main() -> None:
    if not os.getenv("GEMINI_API_KEY"):
        print("Set GEMINI_API_KEY in your environment to run a live extraction.")
        return

    result = extract_job_posting(SAMPLE_POSTING)
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()