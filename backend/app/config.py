from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # MLS Database (Read-Only) - PostgreSQL 16 on Lightsail with RESO data
    mls_db_host: str
    mls_db_port: int = 5432
    mls_db_name: str
    mls_db_username: str
    mls_db_password: str
    mls_database_url: str

    # Application Database (Writable) - For users, activities, embeddings, etc.
    app_db_host: str
    app_db_port: int = 5432
    app_db_name: str
    app_db_username: str
    app_db_password: str
    app_database_url: str

    # Redis
    redis_url: str = "redis://localhost:6379"

    # Authentication
    jwt_secret: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 10080

    # AI / LLM
    openai_api_key: str
    maptiler_api_key: str

    # Environment
    environment: str = "development"

    # AcufyCRM integration
    crm_base_url: str = "http://localhost:8001"
    crm_ingest_api_key: str = ""

    class Config:
        env_file = "../.env"
        env_file_encoding = "utf-8"


settings = Settings()
