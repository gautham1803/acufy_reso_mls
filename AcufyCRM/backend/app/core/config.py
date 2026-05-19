"""Pydantic Settings v2 — single source of truth for all configuration."""
from __future__ import annotations

import json
from typing import Any, Literal

from pydantic import Field, PostgresDsn, RedisDsn, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Application ───────────────────────────────────────────────────────────
    app_env: Literal["development", "staging", "production"] = "development"
    app_secret_key: str = Field(..., min_length=32)
    app_debug: bool = False
    app_version: str = "0.1.0"
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    # ── Database (PostgreSQL 16 + pgvector, psycopg3) ─────────────────────────
    database_url: PostgresDsn = Field(
        default="postgresql+psycopg://acufy:acufy_secret@postgres:5432/acufy_crm"
    )
    db_pool_size: int = 10
    db_max_overflow: int = 20
    db_echo: bool = False

    # ── Redis ─────────────────────────────────────────────────────────────────
    redis_url: RedisDsn = Field(default="redis://redis:6379/0")
    arq_queue_name: str = "acufy_tasks"
    arq_max_jobs: int = 10

    # ── Auth0 ─────────────────────────────────────────────────────────────────
    auth0_domain: str = ""
    auth0_audience: str = ""
    auth0_client_id: str = ""
    auth0_client_secret: str = ""
    # Management API — for user invite + team provisioning
    auth0_mgmt_client_id: str = ""
    auth0_mgmt_client_secret: str = ""

    # ── LLM routing (LiteLLM) ─────────────────────────────────────────────────
    llm_default_model: str = "groq/llama-3.3-70b-versatile"
    llm_fast_model: str = "groq/llama-3.3-70b-versatile"
    llm_embedding_model: str = "text-embedding-3-small"
    llm_fallback_model: str = "gpt-4o-mini"
    llm_budget_per_team_daily_usd: float = 25.0
    llm_budget_per_user_daily_usd: float = 2.0
    llm_max_tokens_per_request: int = 4096
    llm_temperature: float = 0.2
    ollama_base_url: str = ""

    # ── LLM API keys ──────────────────────────────────────────────────────────
    groq_api_key: str = ""
    openai_api_key: str = ""
    anthropic_api_key: str = ""

    # ── Langfuse (self-hosted observability) ──────────────────────────────────
    langfuse_host: str = "http://langfuse:3000"
    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""

    # ── Storage ───────────────────────────────────────────────────────────────
    storage_provider: Literal["minio", "s3"] = "minio"
    storage_bucket: str = "acufy-crm"
    # MinIO
    minio_endpoint: str = "minio:9000"
    minio_access_key: str = ""
    minio_secret_key: str = ""
    minio_secure: bool = False
    # AWS S3 (override for production)
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""
    aws_region: str = "us-east-1"
    s3_bucket_name: str = ""

    # ── Messaging — SMS ───────────────────────────────────────────────────────
    sms_provider: Literal["twilio", "stub"] = "stub"
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_messaging_service_sid: str = ""
    twilio_from_number: str = ""
    twilio_webhook_url: str = ""

    # ── Messaging — Email ─────────────────────────────────────────────────────
    email_provider: Literal["sendgrid", "stub"] = "sendgrid"
    sendgrid_api_key: str = ""
    sendgrid_from_email: str = "noreply@acufy.local"
    sendgrid_webhook_secret: str = ""
    email_from_address: str = "noreply@acufy.local"
    email_from_name: str = "Acufy CRM"

    # ── Calendar ──────────────────────────────────────────────────────────────
    calendar_provider: Literal["google", "microsoft", "stub"] = "google"
    # Google OAuth
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/api/v1/calendar/google/callback"
    # Microsoft Graph OAuth (optional)
    microsoft_client_id: str = ""
    microsoft_client_secret: str = ""
    microsoft_tenant_id: str = "common"
    microsoft_redirect_uri: str = "http://localhost:8000/api/v1/calendar/microsoft/callback"

    # ── Compliance ────────────────────────────────────────────────────────────
    compliance_rule_packs: list[str] = ["universal"]

    # ── Feature flags ─────────────────────────────────────────────────────────
    feature_ollama_enabled: bool = True

    # ── Token encryption key (Fernet) for calendar token storage ─────────────
    # Generate with: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
    token_encryption_key: str = ""

    # ── Multi-tenancy ─────────────────────────────────────────────────────────
    default_tenant_id: str = "00000000-0000-0000-0000-000000000001"

    # ── Lead ingestion API key (shared secret with AcufyHomes backend) ────────
    # Generate with: openssl rand -hex 32
    crm_ingest_api_key: str = ""

    # ── MLS Database (read-only, AcufyHomes RESO data) ───────────────────────
    mls_db_host: str = "ldb.acufy.ai"
    mls_db_port: int = 5432
    mls_db_name: str = "reso_mls"
    mls_db_username: str = ""
    mls_db_password: str = ""

    # ── Validators ────────────────────────────────────────────────────────────
    @field_validator("cors_origins", "compliance_rule_packs", mode="before")
    @classmethod
    def parse_string_list(cls, v: Any) -> list[str]:
        if isinstance(v, list):
            return v
        if isinstance(v, str):
            v = v.strip()
            if v.startswith("["):
                try:
                    return json.loads(v)
                except json.JSONDecodeError:
                    pass
            return [item.strip() for item in v.split(",") if item.strip()]
        return v

    @property
    def auth0_issuer(self) -> str:
        return f"https://{self.auth0_domain}/"

    @property
    def auth0_mgmt_base_url(self) -> str:
        return f"https://{self.auth0_domain}"


# Module-level singleton — import this throughout the app
settings = Settings()
