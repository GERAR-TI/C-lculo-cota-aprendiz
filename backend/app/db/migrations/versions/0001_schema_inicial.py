"""Schema inicial: empresas, planos, assinaturas, licenças, usuários, CBO,
auditoria, eventos de uso — e Row-Level Security para isolamento multi-tenant.

Revision ID: 0001
Revises:
Create Date: 2026-09-11

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# Tabelas que carregam dado de tenant e precisam de isolamento por RLS.
# `empresas` fica de fora: ela É o tenant, não referencia um.
_TABELAS_COM_TENANT = {
    "usuarios": "empresa_id",
    "assinaturas": "empresa_id",
    "licencas": "empresa_id",
    "auditoria_eventos": "tenant_id",
    "eventos_uso": "empresa_id",
}


def _habilitar_rls(tabela: str, coluna_tenant: str) -> None:
    op.execute(f"ALTER TABLE {tabela} ENABLE ROW LEVEL SECURITY")
    op.execute(f"ALTER TABLE {tabela} FORCE ROW LEVEL SECURITY")
    op.execute(
        f"""
        CREATE POLICY tenant_isolation ON {tabela}
        USING (
            {coluna_tenant} = NULLIF(current_setting('app.tenant_id', true), '')::uuid
            OR current_setting('app.is_platform_admin', true) = 'true'
        )
        """
    )


def upgrade() -> None:
    op.create_table(
        "empresas",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("razao_social", sa.String(255), nullable=False),
        sa.Column("cnpj", sa.String(14), nullable=False, unique=True),
        sa.Column("status", sa.String(20), nullable=False, server_default="ativa"),
        sa.Column("criado_em", sa.DateTime(timezone=True), server_default=sa.text("now()")),
    )

    op.create_table(
        "planos",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("nome", sa.String(100), nullable=False),
        sa.Column("modelo_precificacao", sa.String(20), nullable=False),
        sa.Column("preco_base_centavos", sa.Integer, nullable=False, server_default="0"),
        sa.Column("preco_por_assento_centavos", sa.Integer, nullable=True),
        sa.Column("preco_por_uso_centavos", sa.Integer, nullable=True),
        sa.Column("limite_licencas", sa.Integer, nullable=True),
        sa.CheckConstraint(
            "modelo_precificacao IN ('per_seat', 'per_usage')", name="ck_planos_modelo_precificacao"
        ),
    )

    op.create_table(
        "usuarios",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("empresa_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("empresas.id"), nullable=True),
        sa.Column("cognito_sub", sa.String(255), nullable=False, unique=True),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("nome", sa.String(255), nullable=False),
        sa.Column("role", sa.String(20), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="convidado"),
        sa.Column("criado_em", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.Column("ultimo_acesso_em", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "role IN ('platform_admin', 'empresa_admin', 'usuario')", name="ck_usuarios_role"
        ),
        sa.CheckConstraint(
            "(role = 'platform_admin') = (empresa_id IS NULL)", name="ck_usuarios_platform_admin_sem_empresa"
        ),
    )

    op.create_table(
        "assinaturas",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("empresa_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("empresas.id"), nullable=False),
        sa.Column("plano_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("planos.id"), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="trial"),
        sa.Column("inicio_em", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.Column("fim_em", sa.DateTime(timezone=True), nullable=True),
        sa.Column("ciclo_faturamento", sa.String(10), nullable=False, server_default="mensal"),
        sa.CheckConstraint(
            "status IN ('ativa', 'cancelada', 'trial', 'inadimplente')", name="ck_assinaturas_status"
        ),
    )
    op.create_index("ix_assinaturas_empresa_id", "assinaturas", ["empresa_id"])

    op.create_table(
        "licencas",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("empresa_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("empresas.id"), nullable=False),
        sa.Column("assinatura_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("assinaturas.id"), nullable=False),
        sa.Column("usuario_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("usuarios.id"), nullable=True),
        sa.Column("status", sa.String(20), nullable=False, server_default="ativa"),
        sa.Column("ocupada_em", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revogada_em", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint("status IN ('ativa', 'revogada')", name="ck_licencas_status"),
    )
    op.create_index("ix_licencas_empresa_id", "licencas", ["empresa_id"])

    op.create_table(
        "cbo_ocupacoes",
        sa.Column("codigo", sa.String(6), primary_key=True),
        sa.Column("titulo", sa.String(255), nullable=False),
        sa.Column("exige_formacao_profissional", sa.Boolean, nullable=False),
        sa.Column("atualizado_em", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.Column("atualizado_por", postgresql.UUID(as_uuid=True), sa.ForeignKey("usuarios.id"), nullable=True),
    )

    op.create_table(
        "auditoria_eventos",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("tenant_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("empresas.id"), nullable=True),
        sa.Column("usuario_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("usuarios.id"), nullable=False),
        sa.Column("acao", sa.String(100), nullable=False),
        sa.Column("entidade_tipo", sa.String(50), nullable=False),
        sa.Column("entidade_id", sa.String(255), nullable=False),
        sa.Column("detalhes", postgresql.JSONB, nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("ip_origem", sa.String(45), nullable=True),
        sa.Column("ocorrido_em", sa.DateTime(timezone=True), server_default=sa.text("now()")),
    )
    op.create_index("ix_auditoria_eventos_tenant_ocorrido", "auditoria_eventos", ["tenant_id", "ocorrido_em"])

    op.create_table(
        "eventos_uso",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("empresa_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("empresas.id"), nullable=False),
        sa.Column("usuario_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("usuarios.id"), nullable=False),
        sa.Column("tipo_evento", sa.String(50), nullable=False, server_default="calculo_executado"),
        sa.Column("quantidade", sa.Integer, nullable=False, server_default="1"),
        sa.Column("ocorrido_em", sa.DateTime(timezone=True), server_default=sa.text("now()")),
    )
    op.create_index("ix_eventos_uso_empresa_ocorrido", "eventos_uso", ["empresa_id", "ocorrido_em"])

    for tabela, coluna_tenant in _TABELAS_COM_TENANT.items():
        _habilitar_rls(tabela, coluna_tenant)


def downgrade() -> None:
    for tabela in _TABELAS_COM_TENANT:
        op.execute(f"DROP POLICY IF EXISTS tenant_isolation ON {tabela}")

    op.drop_table("eventos_uso")
    op.drop_table("auditoria_eventos")
    op.drop_table("cbo_ocupacoes")
    op.drop_table("licencas")
    op.drop_table("assinaturas")
    op.drop_table("usuarios")
    op.drop_table("planos")
    op.drop_table("empresas")
