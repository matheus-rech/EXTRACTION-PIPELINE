import React from 'react';
import { PdfCitationsViewer } from './PdfCitationsViewer';
import provenance from './provenance_sample.json';

const pdfUrl = '/sample_pdfs/sample_paper.pdf';

export default function App() {
  // For now, no usedCitationIds (will highlight all citations equally)
  const usedCitationIds: string[] = [];

  return (
    <PdfCitationsViewer
      pdfUrl={pdfUrl}
      provenance={provenance}
      usedCitationIds={usedCitationIds}
    />
  );
}
