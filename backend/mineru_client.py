import os
import requests

MINERU_ENDPOINT = os.getenv("MINERU_ENDPOINT", "http://127.0.0.1:8000/extract")


def mineru_extract(file_path: str, save_json: str | None = None) -> dict:
    """Send PDF to a running MinerU API and return structured JSON.

    MinerU is expected to expose an /extract endpoint that accepts multipart/form-data
    with a single 'file' field containing the PDF.
    """
    with open(file_path, "rb") as f:
        resp = requests.post(
            MINERU_ENDPOINT,
            files={"file": (file_path, f, "application/pdf")},
            timeout=300,
        )
    resp.raise_for_status()
    data = resp.json()
    if save_json:
        import json
        with open(save_json, "w", encoding="utf-8") as fd:
            json.dump(data, fd, ensure_ascii=False, indent=2)
    return data
