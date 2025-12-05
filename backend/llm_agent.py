import os
import json
from typing import Dict, Any, List
from openai import OpenAI

_client: OpenAI | None = None


def get_client() -> OpenAI:
    global _client
    if _client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY not set in environment.")
        _client = OpenAI(api_key=api_key)
    return _client


def run_llm(question: str, provenance: Dict[str, Any]) -> Dict[str, Any]:
    \"\"\"Call LLM to get answer + used_citation_ids.

    Returns:
        dict with keys: answer (str), used_citation_ids (List[str])
    \"\"\"
    client = get_client()

    system_prompt = (
        "You are an evidence-based assistant. You must ground your answer "
        "ONLY in the provided provenance JSON. Identify the minimal set of "
        "citation IDs (provenance.pages[*].elements[*].id) that directly "
        "support your answer."
    )

    user_content = (
        "Provenance JSON:\n"
        + json.dumps(provenance)
        + "\n\n"
        + f"Question: {question}\n\n"
        + "Return a JSON object with keys 'answer' and 'used_citation_ids'."
    )

    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
        temperature=0.0,
    )

    content = resp.choices[0].message.content
    try:
        parsed = json.loads(content)
    except Exception:
        # If the model returns non-JSON, wrap it
        parsed = {"answer": content, "used_citation_ids": []}
    if "used_citation_ids" not in parsed:
        parsed["used_citation_ids"] = []
    return parsed
