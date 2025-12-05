export type BBox = [number, number, number, number];

export interface ProvenanceElementCitation {
  id: string;
  type: 'citation';
  citation_text: string;
  ref_nums: number[];
  bbox: BBox;
  context: string;
}

export interface ProvenanceElementReference {
  id: string;
  type: 'reference';
  ref_num: number;
  bbox: BBox;
  text: string;
}

export type ProvenanceElement = ProvenanceElementCitation | ProvenanceElementReference;

export interface ProvenancePage {
  page_index: number;
  width: number;
  height: number;
  elements: ProvenanceElement[];
}

export interface ProvenanceLink {
  citation_id: string;
  reference_ids: string[];
}

export interface Provenance {
  pdf_id: string;
  file_name: string;
  pages: ProvenancePage[];
  links: ProvenanceLink[];
}
