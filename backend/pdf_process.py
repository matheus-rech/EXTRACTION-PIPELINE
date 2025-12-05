import re
from typing import List, Dict, Any

# Simple patterns for inline citations like [1], [1-3], (Smith 2020)
INLINE_PATTERN = re.compile(
    r"\[\d+(?:\s*[-,]\s*\d+)*\]"      # [1], [1-3], [1, 2, 3]
    r"|"
    r"\([A-Z][A-Za-z]+,?\s*\d{4}\)"   # (Smith 2020) or (Smith, 2020)
)


def extract_inline_citations(mineru_json: Dict[str, Any]) -> List[Dict[str, Any]]:
    \"\"\"Extract inline citations from MinerU blocks.

    MinerU JSON is expected to have structure:
    {
      "pages": [
        {
          "page_index": int,
          "width": float,
          "height": float,
          "blocks": [
            {"id": str, "text": str, "bbox": [x0,y0,x1,y1], ...}
          ]
        }, ...
      ]
    }
    \"\"\"
    citations: List[Dict[str, Any]] = []
    for page in mineru_json.get("pages", []):
        page_idx = page.get("page_index", 0)
        for block in page.get("blocks", []):
            text = (block.get("text") or "").strip()
            if not text:
                continue
            for match in INLINE_PATTERN.finditer(text):
                cit_text = match.group()
                citations.append(
                    {
                        "citation": cit_text,
                        "page": page_idx,
                        "bbox": block.get("bbox", [0, 0, 0, 0]),
                        "block_id": block.get("id"),
                        "text": text,
                    }
                )
    return citations


def map_numeric_references(mineru_json: Dict[str, Any]) -> Dict[int, Dict[str, Any]]:
    \"\"\"Map numeric references like '[1] ...' in reference blocks.

    Returns: {ref_num: {"page": int, "bbox": [...], "text": str, "block_id": str}}
    \"\"\"
    ref_map: Dict[int, Dict[str, Any]] = {}
    ref_pattern = re.compile(r"^\s*\[(\d+)\]")

    for page in mineru_json.get("pages", []):
        page_idx = page.get("page_index", 0)
        for block in page.get("blocks", []):
            text = (block.get("text") or "").strip()
            if not text:
                continue
            m = ref_pattern.match(text)
            if not m:
                continue
            ref_num = int(m.group(1))
            ref_map[ref_num] = {
                "page": page_idx,
                "bbox": block.get("bbox", [0, 0, 0, 0]),
                "text": text,
                "block_id": block.get("id"),
            }
    return ref_map
