import os
import json
from mineru_client import mineru_extract
from pdf_process import extract_inline_citations, map_numeric_references
from provenance_builder import build_provenance


def test_pipeline():
    here = os.path.dirname(__file__)
    pdf_path = os.path.abspath(os.path.join(here, "..", "sample_pdfs", "sample_paper.pdf"))

    print(f"[test_pipeline] Using PDF: {pdf_path}")

    mineru_json = mineru_extract(pdf_path, save_json=os.path.join(here, "mineru_output_sample.json"))
    print(f"[test_pipeline] MinerU pages: {len(mineru_json.get('pages', []))}")

    citations = extract_inline_citations(mineru_json)
    print(f"[test_pipeline] Found {len(citations)} inline citations.")

    ref_map = map_numeric_references(mineru_json)
    print(f"[test_pipeline] Found {len(ref_map)} references.")

    prov_path = os.path.join(here, "..", "frontend", "src", "provenance_sample.json")
    provenance = build_provenance("sample_pdf", pdf_path, mineru_json, citations, ref_map, prov_path)

    print(f"[test_pipeline] Provenance JSON written to: {prov_path}")
    print("[test_pipeline] Summary:")
    print("  pages:", len(provenance.get("pages", [])))
    print("  links:", len(provenance.get("links", [])))


if __name__ == "__main__":
    test_pipeline()
