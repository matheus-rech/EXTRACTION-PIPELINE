import json
import re
from pathlib import Path
from typing import Dict, Any, List


def build_provenance(
    pdf_id: str,
    pdf_path: str,
    mineru_json: Dict[str, Any],
    citations: List[Dict[str, Any]],
    ref_map: Dict[int, Dict[str, Any]],
    output_path: str,
) -> Dict[str, Any]:
    \"\"\"Build provenance JSON structure for frontend/LLM.

    Output format:
    {
      "pdf_id": ...,
      "file_name": ...,
      "pages": [
        {
          "page_index": int,
          "width": float,
          "height": float,
          "elements": [
            {
              "id": "cit_0_0",
              "type": "citation",
              "citation_text": "[1]",
              "bbox": [...],
              "context": "...",
              "ref_nums": [1,2]
            },
            {
              "id": "ref_1",
              "type": "reference",
              "ref_num": 1,
              "bbox": [...],
              "text": "..."
            }
          ]
        }, ...
      ],
      "links": [
        {"citation_id": "cit_0_0", "reference_ids": ["ref_1"]}
      ]
    }
    \"\"\"
    pages: Dict[int, Dict[str, Any]] = {}
    links: List[Dict[str, Any]] = []

    # helper to ensure page skeleton
    def ensure_page(idx: int):
        if idx not in pages:
            mineru_page = next(
                (p for p in mineru_json.get("pages", []) if p.get("page_index") == idx),
                None,
            )
            width = mineru_page.get("width", 612) if mineru_page else 612
            height = mineru_page.get("height", 792) if mineru_page else 792
            pages[idx] = {
                "page_index": idx,
                "width": width,
                "height": height,
                "elements": [],
            }

    # Add citations
    for cit in citations:
        idx = cit["page"]
        ensure_page(idx)
        page = pages[idx]
        cit_id = f"cit_{idx}_{len(page['elements'])}"
        nums = [int(x) for x in re.findall(r"\d+", cit["citation"])]

        page["elements"].append(
            {
                "id": cit_id,
                "type": "citation",
                "citation_text": cit["citation"],
                "bbox": cit["bbox"],
                "context": cit["text"],
                "ref_nums": nums,
            }
        )
        # create link objects
        ref_ids = [f"ref_{n}" for n in nums if n in ref_map]
        if ref_ids:
            links.append({"citation_id": cit_id, "reference_ids": ref_ids})

    # Add references
    for ref_num, info in ref_map.items():
        idx = info["page"]
        ensure_page(idx)
        page = pages[idx]
        page["elements"].append(
            {
                "id": f"ref_{ref_num}",
                "type": "reference",
                "ref_num": ref_num,
                "bbox": info["bbox"],
                "text": info["text"],
            }
        )

    provenance = {
        "pdf_id": pdf_id,
        "file_name": Path(pdf_path).name,
        "pages": sorted(pages.values(), key=lambda p: p["page_index"]),
        "links": links,
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(provenance, f, ensure_ascii=False, indent=2)

    return provenance
