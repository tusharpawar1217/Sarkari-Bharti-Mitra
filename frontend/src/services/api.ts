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
} from '../types';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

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
};

export default apiService;
