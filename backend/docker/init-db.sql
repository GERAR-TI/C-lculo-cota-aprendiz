-- Role de aplicação, não-superuser: RLS é ignorado por superusers mesmo com
-- FORCE ROW LEVEL SECURITY, então o backend nunca deve conectar como "postgres".
CREATE ROLE app_user LOGIN PASSWORD 'app_user';

GRANT ALL ON SCHEMA public TO app_user;

-- Tabelas/sequences criadas depois (via Alembic, rodando como "postgres")
-- já nascem com permissão para app_user.
ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public
  GRANT ALL ON TABLES TO app_user;
ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public
  GRANT ALL ON SEQUENCES TO app_user;
