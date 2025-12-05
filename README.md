# Cerebellar-Extract PDF Provenance Pipeline

This project provides an end-to-end example for:

- Extracting structured content from PDFs via MinerU (layout-aware, multi-column, tables, formulas).
- Detecting inline citations and reference entries and building a provenance JSON.
- Visualizing the PDF with overlays for citations and references via React + pdf.js (`react-pdf`).
- Optionally calling an LLM (OpenAI) to determine which citations are actually used in reasoning.

## Quickstart

1. Ensure MinerU API is running locally on port 8000, e.g.:

   ```bash
   mineru api start --port 8000
   ```

2. Install backend:

   ```bash
   cd backend
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   python test_pipeline.py
   ```

   This will call MinerU on `sample_pdfs/sample_paper.pdf` and write
   `frontend/src/provenance_sample.json`.

3. Install frontend:

   ```bash
   cd ../frontend
   npm install
   npm run dev
   ```

4. Open http://localhost:5173 in your browser.

You should see the sample PDF with overlays for citations and references once
you replace `sample_paper.pdf` with a real paper and re-run `test_pipeline.py`.
