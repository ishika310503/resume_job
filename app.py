"""Command-line client for the JDMatch Langflow flow.

Sends a message to the deployed flow and prints the model's answer:
match scores, skill gaps and a ranked list of the stored resumes.
"""
import argparse
import os
import sys

import requests
from dotenv import load_dotenv

load_dotenv()

DEFAULT_MESSAGE = "Rank the resumes against the job description and explain the best match."


def run_flow(message: str, url: str, api_key: str, timeout: int = 120) -> str:
    response = requests.post(
        url,
        json={"input_value": message, "input_type": "chat", "output_type": "chat"},
        headers={"Content-Type": "application/json", "x-api-key": api_key},
        timeout=timeout,
    )
    response.raise_for_status()
    data = response.json()
    try:
        return data["outputs"][0]["outputs"][0]["results"]["message"]["text"]
    except (KeyError, IndexError, TypeError):
        return response.text  # unexpected shape: show the raw response


def main() -> None:
    parser = argparse.ArgumentParser(description="Match resumes to a job description with JDMatch.")
    parser.add_argument("message", nargs="?", default=DEFAULT_MESSAGE, help="What to ask the flow")
    args = parser.parse_args()

    api_key = os.getenv("LANGFLOW_API_KEY")
    url = os.getenv("LANGFLOW_FLOW_URL")
    if not api_key or not url:
        sys.exit("Set LANGFLOW_API_KEY and LANGFLOW_FLOW_URL (see .env.example).")

    try:
        print(run_flow(args.message, url, api_key))
    except requests.exceptions.RequestException as e:
        sys.exit(f"Request to Langflow failed: {e}")


if __name__ == "__main__":
    main()
