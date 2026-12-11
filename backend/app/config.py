"""
BharatGov AI - Configuration Management

Centralized configuration using Pydantic Settings for type safety and validation.
"""

from functools import lru_cache
from pathlib import Path
from typing import List, Literal, Dict, Any
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_DIR = Path(__file__).resolve().parent.parent
_PROJECT_DIR = _BACKEND_DIR.parent


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    model_config = SettingsConfigDict(
        env_file=(str(_PROJECT_DIR / ".env"), str(_BACKEND_DIR / ".env"), ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # =============================================================================
    # API Configuration
    # =============================================================================
    api_host: str = Field(default="0.0.0.0", description="API host")
    api_port: int = Field(default=8000, description="API port")
    api_reload: bool = Field(default=True, description="Auto-reload on code changes")
    api_workers: int = Field(default=4, description="Number of worker processes")
    
    # Security
    secret_key: str = Field(
        default="bharatgov-ai-secret-key-change-in-production-2024",
        description="Secret key for JWT tokens"
    )
    
    # CORS
    cors_origins: str = Field(
        default="http://localhost:3000,http://localhost:5173",
        description="Allowed CORS origins"
    )
    cors_allow_credentials: bool = Field(default=True)

    # Rate Limiting
    rate_limit_per_minute: int = Field(default=60)
    rate_limit_per_hour: int = Field(default=1000)

    # =============================================================================
    # LLM Provider Configuration
    # =============================================================================
    llm_provider: Literal["groq", "gemini", "openai", "anthropic"] = Field(
        default="groq",
        description="LLM provider to use"
    )
    
    # API Keys
    groq_api_key: str = Field(default="", description="Groq API key")
    groq_model: str = Field(default="llama-3.3-70b-versatile")
    
    openai_api_key: str = Field(default="", description="OpenAI API key")
    openai_model: str = Field(default="gpt-4-turbo-preview")
    
    anthropic_api_key: str = Field(default="", description="Anthropic API key")
    anthropic_model: str = Field(default="claude-3-sonnet-20240229")
    
    google_api_key: str = Field(default="", description="Google API key")
    gemini_model: str = Field(default="gemini-pro")

    # =============================================================================
    # Database Configuration
    # =============================================================================
    database_url: str = Field(
        default="postgresql://bharatgov:password@localhost:5432/bharatgov_ai",
        description="PostgreSQL database URL"
    )
    database_pool_size: int = Field(default=10)
    database_max_overflow: int = Field(default=20)
    
    # Supabase (optional)
    supabase_url: str = Field(default="", description="Supabase project URL")
    supabase_anon_key: str = Field(default="", description="Supabase anon key")
    supabase_service_key: str = Field(default="", description="Supabase service role key")

    # =============================================================================
    # Vector Database Configuration
    # =============================================================================
    vector_db_type: Literal["faiss", "chroma", "qdrant"] = Field(default="faiss")
    vector_db_path: str = Field(default="./data/vector_db")
    embedding_model: str = Field(
        default="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    )
    embedding_dimension: int = Field(default=384)
    
    # Qdrant (optional)
    qdrant_url: str = Field(default="")
    qdrant_api_key: str = Field(default="")

    # =============================================================================
    # OCR Configuration
    # =============================================================================
    tesseract_cmd: str = Field(default="")
    tesseract_languages: str = Field(default="mar+hin+eng")
    ocr_confidence_threshold: int = Field(default=60)

    # =============================================================================
    # Document Processing
    # =============================================================================
    max_file_size_mb: int = Field(default=50)
    supported_formats: str = Field(default="pdf,docx")
    chunk_size: int = Field(default=512)
    chunk_overlap: int = Field(default=50)
    min_chunk_size: int = Field(default=100)

    # =============================================================================
    # Retrieval Configuration
    # =============================================================================
    retrieval_method: Literal["dense", "sparse", "hybrid"] = Field(default="hybrid")
    retrieval_top_k: int = Field(default=5)
    rerank_top_k: int = Field(default=3)
    bm25_k1: float = Field(default=1.5)
    bm25_b: float = Field(default=0.75)
    reranker_model: str = Field(default="cross-encoder/ms-marco-MiniLM-L-6-v2")

    # =============================================================================
    # NLP Models
    # =============================================================================
    spacy_model_en: str = Field(default="en_core_web_sm")
    spacy_model_multi: str = Field(default="xx_ent_wiki_sm")
    marathi_ner_model: str = Field(default="l3cube-pune/marathi-ner")
    marathi_embeddings: str = Field(default="l3cube-pune/marathi-sentence-similarity-sbert")
    translation_model: str = Field(default="ai4bharat/indictrans2-en-indic-dist-200M")

    # =============================================================================
    # LangGraph Agent Configuration
    # =============================================================================
    agent_max_iterations: int = Field(default=10)
    agent_timeout_seconds: int = Field(default=120)
    enable_verification_node: bool = Field(default=True)
    abstain_confidence_threshold: float = Field(default=0.6)

    # =============================================================================
    # Eligibility Engine
    # =============================================================================
    age_cutoff_date_format: str = Field(default="%Y-%m-%d")
    default_age_cutoff_month: int = Field(default=1)
    default_age_cutoff_day: int = Field(default=1)
    default_sc_st_relaxation: int = Field(default=5)
    default_obc_relaxation: int = Field(default=3)
    default_ews_relaxation: int = Field(default=0)
    default_pwbd_relaxation: int = Field(default=10)
    default_ex_serviceman_relaxation: int = Field(default=5)

    # =============================================================================
    # Caching
    # =============================================================================
    enable_cache: bool = Field(default=True)
    cache_type: Literal["disk", "redis"] = Field(default="disk")
    cache_ttl_seconds: int = Field(default=86400)  # 24 hours
    redis_url: str = Field(default="redis://localhost:6379/0")

    # =============================================================================
    # Authentication (Optional)
    # =============================================================================
    secret_key: str = Field(default="change-this-secret-key-in-production")
    algorithm: str = Field(default="HS256")
    access_token_expire_minutes: int = Field(default=30)

    # =============================================================================
    # Web Scraping
    # =============================================================================
    scraping_user_agent: str = Field(
        default="BharatGovAI/1.0 (+https://github.com/yourusername/bharatgov-ai)"
    )
    scraping_timeout_seconds: int = Field(default=30)
    scraping_max_retries: int = Field(default=3)
    scraping_rate_limit_delay: int = Field(default=2)
    allowed_scraping_domains: str = Field(
        default="upsc.gov.in,ncs.gov.in,employmentnews.gov.in,mpsc.gov.in"
    )

    # =============================================================================
    # Logging & Monitoring
    # =============================================================================
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO"
    )
    log_format: Literal["json", "text"] = Field(default="json")
    log_file_path: str = Field(default="./logs/app.log")
    
    sentry_dsn: str = Field(default="")
    sentry_environment: str = Field(default="development")

    # =============================================================================
    # Storage
    # =============================================================================
    upload_dir: str = Field(default="./data/uploads")
    temp_dir: str = Field(default="./data/temp")
    document_storage_dir: str = Field(default="./data/documents")
    max_storage_mb: int = Field(default=10000)

    # =============================================================================
    # Evaluation
    # =============================================================================
    eval_dataset_path: str = Field(default="./data/evaluation/labeled_notices.json")
    eval_qa_pairs_path: str = Field(default="./data/evaluation/qa_pairs.json")
    eval_results_dir: str = Field(default="./data/evaluation/results")

    # =============================================================================
    # Feature Flags
    # =============================================================================
    enable_marathi_support: bool = Field(default=True)
    enable_hindi_support: bool = Field(default=True)
    enable_web_scraping: bool = Field(default=True)
    enable_eligibility_engine: bool = Field(default=True)
    enable_document_comparison: bool = Field(default=True)
    enable_calendar_export: bool = Field(default=True)
    enable_feedback_collection: bool = Field(default=True)

    # =============================================================================
    # Development
    # =============================================================================
    debug: bool = Field(default=False)
    testing: bool = Field(default=False)
    development_mode: bool = Field(default=True)

    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return not self.development_mode and not self.debug

    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins as list."""
        return [origin.strip() for origin in self.cors_origins.split(",")]

    @property
    def supported_formats_list(self) -> List[str]:
        """Parse supported formats as list."""
        return [fmt.strip() for fmt in self.supported_formats.split(",")]

    @property
    def allowed_domains_list(self) -> List[str]:
        """Parse allowed scraping domains as list."""
        return [domain.strip() for domain in self.allowed_scraping_domains.split(",")]

    def get_llm_config(self) -> Dict[str, Any]:
        """Get LLM configuration for the selected provider."""
        configs = {
            "groq": {
                "api_key": self.groq_api_key,
                "model": self.groq_model,
                "provider": "groq"
            },
            "openai": {
                "api_key": self.openai_api_key,
                "model": self.openai_model,
                "provider": "openai"
            },
            "anthropic": {
                "api_key": self.anthropic_api_key,
                "model": self.anthropic_model,
                "provider": "anthropic"
            },
            "gemini": {
                "api_key": self.google_api_key,
                "model": self.gemini_model,
                "provider": "gemini"
            }
        }
        return configs.get(self.llm_provider, configs["groq"])


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    
    Uses lru_cache to ensure settings are loaded only once.
    """
    return Settings()


# Convenience export
settings = get_settings()
