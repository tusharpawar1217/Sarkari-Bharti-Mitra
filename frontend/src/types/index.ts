/**
 * BharatGov AI - TypeScript Type Definitions
 */

export type Language = 'en' | 'hi' | 'mr';

export type Category = 'GENERAL' | 'SC' | 'ST' | 'OBC' | 'EWS';

export interface DocumentUploadResponse {
  document_id: string;
  filename: string;
  file_size_bytes: number;
  detected_language: Language;
  page_count: number;
  has_scanned_pages: boolean;
  processing_time_seconds: number;
  message: string;
}

export interface VacancyBreakdown {
  total: number;
  general?: number;
  sc?: number;
  st?: number;
  obc?: number;
  ews?: number;
  pwbd?: number;
  ex_serviceman?: number;
}

export interface AgeLimit {
  minimum_age?: number;
  maximum_age?: number;
  cutoff_date?: string;
  relaxations: Record<string, number>;
}

export interface QualificationRequirement {
  degree_level: string;
  required_degrees: string[];
  streams?: string[];
  minimum_percentage?: number;
  equivalent_degrees_accepted: boolean;
  additional_requirements?: string;
}

export interface ImportantDate {
  event: string;
  date: string;
  time?: string;
}

export interface SelectionProcess {
  stages: string[];
  description?: string;
}

export interface FeeStructure {
  general?: number;
  obc?: number;
  sc_st?: number;
  ews?: number;
  pwbd?: number;
  female?: number;
  exemptions?: string;
}

export interface RecruitmentExtraction {
  document_id: string;
  organization?: string;
  advertisement_number?: string;
  posts: string[];
  vacancies: VacancyBreakdown;
  qualification: QualificationRequirement;
  age_limit: AgeLimit;
  fee?: FeeStructure;
  important_dates: ImportantDate[];
  selection_process: SelectionProcess;
  application_link?: string;
  official_website?: string;
  extracted_at: string;
  confidence_score: number;
}

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  language?: Language;
}

export interface Citation {
  page_number: number;
  section?: string;
  quoted_text: string;
  confidence: number;
}

export interface ChatResponse {
  answer: string;
  citations: Citation[];
  confidence_score: number;
  abstained: boolean;
  detected_language: Language;
  answer_language: Language;
  processing_time_seconds: number;
}

export interface CandidateProfile {
  date_of_birth: string;
  category: Category;
  gender?: string;
  nationality: string;
  domicile_state?: string;
  highest_qualification: string;
  degree_name: string;
  stream?: string;
  graduation_year: number;
  percentage?: number;
  has_disability: boolean;
  disability_type?: string;
  disability_percentage?: number;
  is_ex_serviceman: boolean;
  service_years?: number;
  has_experience: boolean;
  experience_years?: number;
}

export interface EligibilityCriterion {
  criterion_name: string;
  status: 'ELIGIBLE' | 'NOT_ELIGIBLE' | 'NEEDS_VERIFICATION';
  details: string;
  cited_clause?: string;
  page_reference?: number;
}

export interface EligibilityReport {
  document_id: string;
  candidate_profile: CandidateProfile;
  overall_status: 'ELIGIBLE' | 'NOT_ELIGIBLE' | 'NEEDS_VERIFICATION';
  criteria_evaluations: EligibilityCriterion[];
  required_documents: string[];
  warnings: string[];
  recommendations: string[];
  generated_at: string;
}

export interface HealthResponse {
  status: string;
  version: string;
  timestamp: string;
  database_connected: boolean;
  vector_db_initialized: boolean;
  llm_provider: string;
}

export interface UploadProgress {
  progress: number;
  status: 'uploading' | 'processing' | 'complete' | 'error';
  message?: string;
}
