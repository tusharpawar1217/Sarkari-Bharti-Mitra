/**
 * BharatGov AI - API Service
 */
import axios, { AxiosProgressEvent } from 'axios';
import {
  DocumentUploadResponse,
  RecruitmentExtraction,
  ChatResponse,
  ChatMessage,
  EligibilityReport,
  CandidateProfile,
  HealthResponse,
  Language,
  ProfileFormData,
  DocumentEligibilityResponse,
  PhysicalCheckResult,
  JobCatalogItem,
  JobMatchResponse,
  BackupPathwaysResponse,
  QuizQuestion,
  NotificationsFeedResponse,
  AuthTokenResponse,
  AuthUserWithProfile,
  PrivateUserProfile,
  PrivateUserDocument,
  PrivateJobValidationResponse,
} from '../types';

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ||
  import.meta.env.VITE_API_URL ||
  'http://localhost:8000';

export const ACCESS_TOKEN_KEY = 'bharatgov_access_token';
export const REFRESH_TOKEN_KEY = 'bharatgov_refresh_token';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem(ACCESS_TOKEN_KEY);
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    if (
      error.response?.status === 401 &&
      !originalRequest?._retry &&
      !String(originalRequest?.url || '').includes('/auth/login') &&
      !String(originalRequest?.url || '').includes('/auth/refresh')
    ) {
      const refresh = localStorage.getItem(REFRESH_TOKEN_KEY);
      if (refresh) {
        originalRequest._retry = true;
        try {
          const res = await axios.post<AuthTokenResponse>(
            `${API_BASE_URL}/api/v1/auth/refresh`,
            { refresh_token: refresh }
          );
          localStorage.setItem(ACCESS_TOKEN_KEY, res.data.access_token);
          localStorage.setItem(REFRESH_TOKEN_KEY, res.data.refresh_token);
          originalRequest.headers.Authorization = `Bearer ${res.data.access_token}`;
          return api(originalRequest);
        } catch {
          localStorage.removeItem(ACCESS_TOKEN_KEY);
          localStorage.removeItem(REFRESH_TOKEN_KEY);
        }
      }
    }
    return Promise.reject(error);
  }
);

export const apiService = {
  // Health check
  async checkHealth(): Promise<HealthResponse> {
    const response = await api.get<HealthResponse>('/api/v1/health');
    return response.data;
  },

  // Document upload
  async uploadDocument(
    file: File,
    language_hint?: Language,
    onProgress?: (progress: number) => void
  ): Promise<DocumentUploadResponse> {
    const formData = new FormData();
    formData.append('file', file);
    
    if (language_hint) {
      formData.append('language_hint', language_hint);
    }

    const response = await api.post<DocumentUploadResponse>(
      '/api/v1/ingestion/upload',
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        onUploadProgress: (progressEvent: AxiosProgressEvent) => {
          if (progressEvent.total && onProgress) {
            const progress = Math.round(
              (progressEvent.loaded * 100) / progressEvent.total
            );
            onProgress(progress);
          }
        },
      }
    );

    return response.data;
  },

  // Extract structured data
  async extractData(documentId: string): Promise<RecruitmentExtraction> {
    const response = await api.post<RecruitmentExtraction>(
      `/api/v1/extraction/extract/${documentId}`
    );
    return response.data;
  },

  // Chat/Q&A
  async askQuestion(
    documentId: string,
    question: string,
    language: Language = 'en',
    conversationHistory: ChatMessage[] = []
  ): Promise<ChatResponse> {
    const response = await api.post<ChatResponse>('/api/v1/chat/ask', {
      document_id: documentId,
      question,
      language,
      conversation_history: conversationHistory,
    });
    return response.data;
  },

  // Eligibility check
  async checkEligibility(
    documentId: string,
    candidateProfile: CandidateProfile
  ): Promise<EligibilityReport> {
    const response = await api.post<EligibilityReport>(
      '/api/v1/eligibility/check',
      {
        document_id: documentId,
        candidate_profile: candidateProfile,
      }
    );
    return response.data;
  },

  // Check eligibility against an uploaded/extracted PDF document
  async checkDocumentEligibility(
    documentId: string,
    profileData: ProfileFormData
  ): Promise<DocumentEligibilityResponse> {
    const response = await api.post<DocumentEligibilityResponse>(
      `/api/v1/eligibility/check-document/${documentId}`,
      profileData
    );
    return response.data;
  },

  // Standalone eligibility check against custom rules
  async checkStandaloneEligibility(
    profileData: ProfileFormData,
    rulesData: {
      job_title: string;
      age_rule: { min_age: number; max_age: number };
      qualification_rule: { required_level: string; required_fields: string[]; allow_higher: boolean };
    }
  ): Promise<DocumentEligibilityResponse> {
    const response = await api.post<DocumentEligibilityResponse>(
      '/api/v1/eligibility/check',
      {
        profile_data: profileData,
        rules_data: {
          ...rulesData,
          age_rule: {
            ...rulesData.age_rule,
            relaxations: [
              { category: 'sc', years: 5, description: '5 years SC relaxation' },
              { category: 'st', years: 5, description: '5 years ST relaxation' },
              { category: 'obc', years: 3, description: '3 years OBC relaxation' },
            ],
          },
        },
      }
    );
    return response.data;
  },

  // Physical standards check (Police / CAPF / Defence)
  async checkPhysicalStandards(payload: {
    force_type: string;
    gender: string;
    category: string;
    is_hill_area: boolean;
    height_cm: number;
    weight_kg?: number;
    chest_unexpanded_cm?: number;
    chest_expanded_cm?: number;
  }): Promise<PhysicalCheckResult> {
    const response = await api.post<PhysicalCheckResult>(
      '/api/v1/eligibility/physical-check',
      payload
    );
    return response.data;
  },

  // Job Radar catalog
  async getJobCatalog(params?: {
    sector?: string;
    state?: string;
    search?: string;
  }): Promise<{
    total: number;
    sectors: string[];
    jobs: JobCatalogItem[];
    official_portals: Array<{ source_id: string; name: string; base_url: string; source_type: string }>;
  }> {
    const response = await api.get('/api/v1/jobs/catalog', { params });
    return response.data;
  },

  // AI Profile-to-Job Match Score
  async matchJobs(profileData: ProfileFormData): Promise<JobMatchResponse> {
    const response = await api.post<JobMatchResponse>('/api/v1/jobs/match', profileData);
    return response.data;
  },

  // Parallel backup pathways & syllabus overlap
  async getBackupPathways(jobId: string): Promise<BackupPathwaysResponse> {
    const response = await api.get<BackupPathwaysResponse>(`/api/v1/jobs/pathways/${jobId}`);
    return response.data;
  },

  // Side-by-side career comparison matrix
  async compareJobs(jobIds: string[]): Promise<{ count: number; jobs: JobCatalogItem[] }> {
    const response = await api.post('/api/v1/jobs/compare', { job_ids: jobIds });
    return response.data;
  },

  // Export eligibility report (html | markdown | json)
  async downloadEligibilityReport(payload: {
    format: 'html' | 'markdown' | 'json';
    profile_data: ProfileFormData;
    document_id?: string;
    job_title?: string;
    min_age?: number;
    max_age?: number;
    required_level?: string;
  }): Promise<Blob> {
    const response = await api.post('/api/v1/reports/eligibility', payload, {
      responseType: 'blob',
    });
    return response.data;
  },

  // Download .ics calendar for extracted document dates
  getCalendarDownloadUrl(documentId: string): string {
    return `${API_BASE_URL}/api/v1/reports/calendar/${documentId}`;
  },

  // Quiz questions
  async getQuizQuestions(category?: string, limit: number = 10): Promise<{
    total: number;
    categories: string[];
    questions: QuizQuestion[];
  }> {
    const response = await api.get('/api/v1/quiz/questions', {
      params: { category: category && category !== 'All' ? category : undefined, limit },
    });
    return response.data;
  },

  async generateDocumentQuiz(documentId: string, count: number = 5): Promise<{
    source: string;
    total: number;
    questions: QuizQuestion[];
  }> {
    const response = await api.post(`/api/v1/quiz/generate-from-document/${documentId}`, null, {
      params: { count },
    });
    return response.data;
  },

  // Government Job Notifications Board
  async getJobNotifications(params?: {
    board_type?: string;
    qualification?: string;
    state?: string;
    sector?: string;
    search?: string;
    sort_by?: string;
  }): Promise<NotificationsFeedResponse> {
    const response = await api.get<NotificationsFeedResponse>('/api/v1/jobs/notifications', {
      params,
    });
    return response.data;
  },

  getNotificationCalendarUrl(notificationId: string): string {
    return `${API_BASE_URL}/api/v1/reports/notification-calendar/${notificationId}`;
  },

  // Authentication & Private User Vault
  async registerUser(payload: {
    email: string;
    password: string;
    full_name: string;
    phone_number?: string;
  }): Promise<AuthUserWithProfile> {
    const response = await api.post<AuthUserWithProfile>('/api/v1/auth/register', payload);
    return response.data;
  },

  async loginUser(email: string, password: string): Promise<AuthTokenResponse> {
    const response = await api.post<AuthTokenResponse>('/api/v1/auth/login', {
      email,
      password,
    });
    localStorage.setItem(ACCESS_TOKEN_KEY, response.data.access_token);
    localStorage.setItem(REFRESH_TOKEN_KEY, response.data.refresh_token);
    return response.data;
  },

  async logoutUser(): Promise<void> {
    try {
      if (localStorage.getItem(ACCESS_TOKEN_KEY)) {
        await api.post('/api/v1/auth/logout');
      }
    } finally {
      localStorage.removeItem(ACCESS_TOKEN_KEY);
      localStorage.removeItem(REFRESH_TOKEN_KEY);
    }
  },

  async getMyProfile(): Promise<AuthUserWithProfile> {
    const response = await api.get<AuthUserWithProfile>('/api/v1/users/me/profile');
    return response.data;
  },

  async saveMyProfile(profile: PrivateUserProfile): Promise<PrivateUserProfile> {
    const response = await api.post<PrivateUserProfile>('/api/v1/users/me/profile', profile);
    return response.data;
  },

  async uploadPrivateDocument(
    documentType: string,
    file: File
  ): Promise<PrivateUserDocument> {
    const formData = new FormData();
    formData.append('document_type', documentType);
    formData.append('file', file);
    const response = await api.post<PrivateUserDocument>(
      '/api/v1/users/me/documents',
      formData,
      {
        params: { document_type: documentType },
        headers: { 'Content-Type': 'multipart/form-data' },
      }
    );
    return response.data;
  },

  async getPrivateDocuments(): Promise<PrivateUserDocument[]> {
    const response = await api.get<PrivateUserDocument[]>('/api/v1/users/me/documents');
    return response.data;
  },

  async extractPrivateDocument(documentId: number): Promise<{
    success: boolean;
    document_id: number;
    is_verified: boolean;
    extracted_data: Record<string, any>;
  }> {
    const response = await api.post(`/api/v1/users/me/documents/${documentId}/extract`);
    return response.data;
  },

  async deletePrivateDocument(documentId: number): Promise<void> {
    await api.delete(`/api/v1/users/me/documents/${documentId}`);
  },

  async validateJobWithPrivateVault(payload: {
    notification_id?: string;
    document_id?: string;
    job_title?: string;
    min_age?: number;
    max_age?: number;
    required_level?: string;
  }): Promise<PrivateJobValidationResponse> {
    const response = await api.post<PrivateJobValidationResponse>(
      '/api/v1/users/me/validate-job',
      payload
    );
    return response.data;
  },
};

export default apiService;
