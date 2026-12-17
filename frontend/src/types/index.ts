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

export type ProfileCategory = 'general' | 'sc' | 'st' | 'obc' | 'ews';
export type ProfileGender = 'male' | 'female' | 'other';
export type EducationLevel =
  | 'high_school'
  | 'intermediate'
  | 'diploma'
  | 'bachelors'
  | 'masters'
  | 'doctorate';

export interface ProfileFormData {
  name: string;
  date_of_birth: string;
  gender: ProfileGender;
  category: ProfileCategory;
  is_pwd: boolean;
  disability_type: string;
  disability_percentage?: number;
  is_ex_serviceman: boolean;
  domicile_state: string;
  qualifications: Array<{
    level: EducationLevel;
    field: string;
    percentage?: number;
  }>;
  work_experience_years: number;
}

export interface DocumentChecklistItem {
  name: string;
  description: string;
  mandatory: boolean;
  category_specific: boolean;
}

export interface RuleCheckDetail {
  rule_type: string;
  eligible: boolean;
  reason?: string;
  age?: number;
  min_age?: number;
  max_age?: number;
  effective_max_age?: number;
  relaxation_applied?: number;
  required_level?: string;
  candidate_level?: string;
}

export interface DocumentEligibilityResponse {
  success: boolean;
  document_id?: string;
  result: {
    candidate_name: string;
    job_title: string;
    job_code?: string;
    eligible: boolean;
    confidence: number;
    rules_checked: RuleCheckDetail[];
    recommendations: string[];
    missing_requirements: string[];
    checked_at: string;
  };
  summary: string;
  required_documents?: DocumentChecklistItem[];
}

export interface PhysicalCheckResult {
  success: boolean;
  force_type: string;
  force_label: string;
  eligible: boolean;
  checks: Array<{
    metric: string;
    required: string;
    candidate: string;
    eligible: boolean;
    relaxation_cm: number;
  }>;
  pet_benchmark: string;
  bmi?: number | null;
}

export interface JobCatalogItem {
  job_id: string;
  title: string;
  organization: string;
  sector: string;
  level: string;
  state: string;
  min_age: number;
  max_age: number;
  required_level: EducationLevel;
  vacancies: number;
  pay_level: string;
  starting_gross: string;
  application_window: string;
  selection_stages: string[];
  syllabus_tags: string[];
  competition: string;
  career_growth: string;
  official_url: string;
  physical_required?: boolean;
  is_uploaded?: boolean;
}

export interface MatchedJobItem extends JobCatalogItem {
  eligible: boolean;
  match_score: number;
  candidate_age: number;
  effective_max_age: number;
  relaxation_years: number;
  years_remaining: number;
  missing_requirements: string[];
  recommendations: string[];
}

export interface JobMatchResponse {
  candidate_name: string;
  total_evaluated: number;
  eligible_count: number;
  matches: MatchedJobItem[];
  required_documents: DocumentChecklistItem[];
}

export interface BackupPathwayItem extends JobCatalogItem {
  overlap_pct: number;
  overlap_reason: string;
}

export interface BackupPathwaysResponse {
  primary: JobCatalogItem;
  backup_pathways: BackupPathwayItem[];
}

export interface QuizQuestion {
  id: string;
  category: string;
  difficulty: string;
  question: string;
  options: string[];
  correct_index: number;
  explanation: string;
}

export type NotificationBoardType =
  | 'all'
  | 'latest_jobs'
  | 'admit_card'
  | 'result'
  | 'answer_key'
  | 'upcoming';

export interface JobNotificationItem {
  notification_id: string;
  board_type: Exclude<NotificationBoardType, 'all'>;
  title: string;
  organization: string;
  advt_no: string;
  sector: string;
  state: string;
  qualification_level: EducationLevel;
  qualification_label: string;
  vacancies: number;
  vacancy_breakdown: Record<string, number>;
  min_age: number;
  max_age: number;
  fee: Record<string, number>;
  pay_scale: string;
  start_date: string;
  last_date: string;
  exam_date?: string | null;
  selection_stages: string[];
  highlights: string[];
  official_url: string;
  is_new: boolean;
  is_uploaded?: boolean;
  physical_required?: boolean;
  days_left?: number | null;
  is_expired?: boolean;
}

export interface NotificationsFeedResponse {
  total: number;
  counts: Record<NotificationBoardType, number>;
  sectors: string[];
  states: string[];
  notifications: JobNotificationItem[];
}

export interface AuthTokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
}

export interface PrivateUserProfile {
  id?: number;
  user_id?: number;
  date_of_birth?: string | null;
  gender?: string | null;
  category?: string | null;
  highest_qualification?: string | null;
  degree_name?: string | null;
  specialization?: string | null;
  percentage?: number | null;
  passing_year?: number | null;
  university?: string | null;
  total_experience_years?: number | null;
  current_organization?: string | null;
  is_pwd: boolean;
  disability_type?: string | null;
  disability_percentage?: number | null;
  is_ex_serviceman: boolean;
  service_years?: number | null;
  state?: string | null;
  city?: string | null;
  aadhar_number?: string | null;
  pan_number?: string | null;
}

export interface AuthUserWithProfile {
  id: number;
  email: string;
  full_name: string;
  phone_number?: string | null;
  is_active: boolean;
  is_verified: boolean;
  created_at: string;
  profile?: PrivateUserProfile | null;
}

export interface PrivateUserDocument {
  id: number;
  user_id: number;
  document_type: string;
  document_name: string;
  file_size_bytes: number;
  mime_type: string;
  is_verified: boolean;
  verified_at?: string | null;
  extracted_data?: {
    document_type?: string;
    text_preview?: string;
    char_count?: number;
    extracted_fields?: Record<string, any>;
  } | null;
  uploaded_at: string;
}

export interface PrivateJobValidationResponse {
  success: boolean;
  private_user: string;
  job_title: string;
  eligible: boolean;
  eligibility_confidence: number;
  doc_readiness_pct: number;
  rules_checked: RuleCheckDetail[];
  missing_requirements: string[];
  recommendations: string[];
  documents_present: Array<{
    required_name: string;
    mandatory: boolean;
    uploaded_file: string;
    document_type: string;
    verified: boolean;
  }>;
  documents_missing: Array<{
    required_name: string;
    description: string;
    mandatory: boolean;
    suggested_types: string[];
  }>;
  profile_snapshot: {
    full_name: string;
    date_of_birth?: string | null;
    category?: string | null;
    highest_qualification?: string | null;
    state?: string | null;
    aadhar_masked?: string | null;
    pan_number?: string | null;
  };
}
