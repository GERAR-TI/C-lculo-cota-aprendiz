from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="COTA_", env_file=".env", extra="ignore")

    ambiente: str = "local"

    # Conexão local (role sem privilégio de bypass de RLS) — só usada quando ambiente == "local".
    database_url: str = "postgresql+psycopg://app_user:app_user@localhost:5432/cota_aprendiz"
    # Conexão usada só pelo Alembic (role dona das tabelas, roda DDL/RLS) — local e homolog/prod
    # (migrações rodam via psycopg de dentro do runner de CI, não via Data API).
    migrations_database_url: str = (
        "postgresql+psycopg://postgres:postgres@localhost:5432/cota_aprendiz"
    )

    # Fora de ambiente local: conexão via RDS Data API (ver config/database.py).
    database_name: str = "cota_aprendiz"
    aurora_cluster_arn: str = ""
    aurora_secret_arn: str = ""

    cognito_user_pool_id: str = ""
    cognito_region: str = "sa-east-1"


settings = Settings()
