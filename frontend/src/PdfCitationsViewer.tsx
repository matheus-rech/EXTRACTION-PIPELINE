import React from 'react';
import { Document, Page, pdfjs } from 'react-pdf';
import type {
  Provenance,
  ProvenanceElementCitation,
  ProvenanceElementReference,
} from './types';

pdfjs.GlobalWorkerOptions.workerSrc = `//cdnjs.cloudflare.com/ajax/libs/pdf.js/${pdfjs.version}/pdf.worker.min.js`;

interface PdfCitationsViewerProps {
  pdfUrl: string;
  provenance: Provenance;
  usedCitationIds?: string[];
}

const PAGE_WIDTH = 800;

export const PdfCitationsViewer: React.FC<PdfCitationsViewerProps> = ({
  pdfUrl,
  provenance,
  usedCitationIds,
}) => {
  const [numPages, setNumPages] = React.useState<number | null>(null);
  const [currentPage, setCurrentPage] = React.useState(1);

  const onDocumentLoadSuccess = ({ numPages }: { numPages: number }) => {
    setNumPages(numPages);
  };

  const pageData = provenance.pages.find((p) => p.page_index === currentPage - 1) ?? null;

  const isUsed = (id: string) =>
    !usedCitationIds || usedCitationIds.length === 0 || usedCitationIds.includes(id);

  const allCitations: ProvenanceElementCitation[] = provenance.pages.flatMap((p) =>
    p.elements.filter((e) => e.type === 'citation') as ProvenanceElementCitation[]
  );

  const allReferences: ProvenanceElementReference[] = provenance.pages.flatMap((p) =>
    p.elements.filter((e) => e.type === 'reference') as ProvenanceElementReference[]
  );

  const linksMap = new Map<string, string[]>();
  provenance.links.forEach((l) => linksMap.set(l.citation_id, l.reference_ids));

  const goToCitation = (cit: ProvenanceElementCitation) => {
    const page = provenance.pages.find((p) =>
      p.elements.some((e) => e.id === cit.id)
    );
    if (!page) return;
    setCurrentPage(page.page_index + 1);
  };

  return (
    <div style={{ display: 'flex', height: '100vh', fontFamily: 'system-ui, sans-serif' }}>
      {/* Sidebar */}
      <div
        style={{
          width: '280px',
          borderRight: '1px solid #ddd',
          padding: '8px',
          overflowY: 'auto',
          fontSize: '12px',
        }}
      >
        <h3 style={{ fontSize: '13px', fontWeight: 600, marginBottom: '4px' }}>Citations</h3>
        {allCitations.map((cit) => (
          <button
            key={cit.id}
            onClick={() => goToCitation(cit)}
            style={{
              display: 'block',
              width: '100%',
              textAlign: 'left',
              marginBottom: '4px',
              padding: '4px',
              border: '1px solid #ddd',
              borderRadius: '4px',
              backgroundColor: isUsed(cit.id) ? '#e0f0ff' : '#f4f4f4',
              cursor: 'pointer',
            }}
          >
            <div style={{ fontFamily: 'monospace' }}>{cit.citation_text}</div>
            <div
              style={{
                fontSize: '10px',
                color: '#555',
                marginTop: '2px',
                overflow: 'hidden',
                textOverflow: 'ellipsis',
                whiteSpace: 'nowrap',
              }}
            >
              {cit.context}
            </div>
          </button>
        ))}

        <h3
          style={{
            fontSize: '13px',
            fontWeight: 600,
            marginTop: '10px',
            marginBottom: '4px',
          }}
        >
          References
        </h3>
        {allReferences
          .sort((a, b) => a.ref_num - b.ref_num)
          .map((ref) => (
            <div key={ref.id} style={{ marginBottom: '4px' }}>
              <span style={{ fontFamily: 'monospace', fontWeight: 600 }}>
                [{ref.ref_num}]
              </span>{' '}
              <span>{ref.text}</span>
            </div>
          ))}
      </div>

      {/* PDF viewer */}
      <div
        style={{
          flex: 1,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          padding: '8px',
          overflowY: 'auto',
        }}
      >
        <div style={{ marginBottom: '8px', fontSize: '12px' }}>
          <button
            onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
            disabled={currentPage <= 1}
            style={{ marginRight: '8px' }}
          >
            ◀
          </button>
          <span>
            Page {currentPage} / {numPages ?? '–'}
          </span>
          <button
            onClick={() =>
              setCurrentPage((p) =>
                numPages ? Math.min(numPages, p + 1) : p
              )
            }
            disabled={!numPages || currentPage >= (numPages ?? 0)}
            style={{ marginLeft: '8px' }}
          >
            ▶
          </button>
        </div>

        <div style={{ position: 'relative' }}>
          <Document file={pdfUrl} onLoadSuccess={onDocumentLoadSuccess}>
            <Page pageNumber={currentPage} width={PAGE_WIDTH} />
          </Document>

          {/* Overlay */}
          {pageData &&
            pageData.elements.map((el) => {
              const [x0, y0, x1, y1] = el.bbox as [number, number, number, number];
              const scale = PAGE_WIDTH / pageData.width;
              const left = x0 * scale;
              const top = y0 * scale;
              const width = (x1 - x0) * scale;
              const height = (y1 - y0) * scale;

              const isCitation = el.type === 'citation';
              const used = isCitation ? isUsed(el.id) : true;

              return (
                <div
                  key={el.id}
                  style={{
                    position: 'absolute',
                    left,
                    top,
                    width,
                    height,
                    border: isCitation
                      ? `2px solid ${used ? 'rgba(0, 120, 255, 0.9)' : 'rgba(150,150,150,0.7)'}`
                      : '2px solid rgba(0, 160, 0, 0.9)',
                    backgroundColor: isCitation
                      ? used
                        ? 'rgba(0, 120, 255, 0.15)'
                        : 'rgba(180, 180, 180, 0.1)'
                      : 'rgba(0, 160, 0, 0.15)',
                    pointerEvents: 'none',
                  }}
                  title={
                    isCitation
                      ? `Citation ${el.citation_text}`
                      : `Reference ${(el as ProvenanceElementReference).ref_num}`
                  }
                />
              );
            })}
        </div>
      </div>
    </div>
  );
};
