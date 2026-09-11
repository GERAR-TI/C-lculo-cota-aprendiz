from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="COTA_", env_file=".env", extra="ignore")

    ambiente: str = "local"

    # Conexão usada pela aplicação (role sem privilégio de bypass de RLS).
    database_url: str = "postgresql+psycopg://app_user:app_user@localhost:5432/cota_aprendiz"
    # Conexão usada só pelo Alembic (role dona das tabelas, roda DDL/RLS).
    migrations_database_url: str = (
        "postgresql+psycopg://postgres:postgres@localhost:5432/cota_aprendiz"
    )

    cognito_user_pool_id: str = ""
    cognito_region: str = "sa-east-1"


settings = Settings()
