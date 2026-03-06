import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import (
    GROQ_API_KEY_ENV_VAR,
    GROQ_MODELS_URL,
    GROQ_TEST_TIMEOUT_SECONDS,
    NETWORK_TEST_TIMEOUT_SECONDS,
    NETWORK_TEST_URL,
)


def main():
    load_dotenv()
    api_key = os.getenv(GROQ_API_KEY_ENV_VAR)

    print("--- Groq connectivity test ---")
    if not api_key:
        print("Missing GROQ_API_KEY in .env")
        raise SystemExit(1)

    print(f"API key present: {api_key[:5]}...{api_key[-4:]}")
    try:
        requests.get(NETWORK_TEST_URL, timeout=NETWORK_TEST_TIMEOUT_SECONDS)
        print("Internet check OK")
    except Exception:
        print("Warning: Internet check failed")

    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    try:
        response = requests.get(GROQ_MODELS_URL, headers=headers, timeout=GROQ_TEST_TIMEOUT_SECONDS)
        print(f"Groq response status: {response.status_code}")
        if response.status_code == 200:
            print(f"Models available: {len(response.json().get('data', []))}")
        else:
            print(response.text[:500])
    except Exception as exc:
        print(f"Groq check failed: {exc}")


if __name__ == "__main__":
    main()

