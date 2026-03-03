export interface LLMAnalysis {
  summary: string;
  key_points: string[];
  document_type: string;
  important_entities: string[];
}

export interface DocumentResponse {
  filename: string;
  text_length: number;
  cached: boolean;
  llm_analysis: LLMAnalysis;
}
