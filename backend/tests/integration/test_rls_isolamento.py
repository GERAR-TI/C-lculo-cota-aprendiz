import uuid
from collections.abc import Iterator

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.modules.empresas.models import Empresa
from app.modules.usuarios.models import Usuario
from tests.integration.conftest import definir_contexto_tenant


@pytest.fixture
def duas_empresas_com_usuarios(sessao_postgres: Session) -> Iterator[tuple[Empresa, Empresa, Usuario, Usuario]]:
    sufixo = uuid.uuid4().hex[:10]
    empresa_a = Empresa(razao_social="Empresa A", cnpj=f"1{sufixo}")
    empresa_b = Empresa(razao_social="Empresa B", cnpj=f"2{sufixo}")
    sessao_postgres.add_all([empresa_a, empresa_b])
    sessao_postgres.flush()

    usuario_a = Usuario(
        id=uuid.uuid4(),
        empresa_id=empresa_a.id,
        cognito_sub=f"sub-a-{sufixo}",
        email=f"a-{sufixo}@exemplo.com",
        nome="Usuária A",
        role="usuario",
        status="ativo",
    )
    usuario_b = Usuario(
        id=uuid.uuid4(),
        empresa_id=empresa_b.id,
        cognito_sub=f"sub-b-{sufixo}",
        email=f"b-{sufixo}@exemplo.com",
        nome="Usuário B",
        role="usuario",
        status="ativo",
    )
    sessao_postgres.add_all([usuario_a, usuario_b])
    sessao_postgres.commit()

    yield empresa_a, empresa_b, usuario_a, usuario_b

    # `sessao_postgres` só faz rollback no teardown do fixture de conftest,
    # que não desfaz o commit acima — a limpeza precisa ser explícita. Sem
    # `relationship()` mapeado entre Usuario/Empresa, o unit-of-work não
    # conhece a ordem de dependência entre as duas tabelas — o flush
    # intermediário garante que os usuários somem antes de apagar a empresa
    # (senão a FK de `usuarios.empresa_id` barra o DELETE).
    sessao_postgres.delete(usuario_a)
    sessao_postgres.delete(usuario_b)
    sessao_postgres.flush()
    sessao_postgres.delete(empresa_a)
    sessao_postgres.delete(empresa_b)
    sessao_postgres.commit()


def test_tenant_nao_enxerga_dado_de_outro_tenant(duas_empresas_com_usuarios, fabrica_sessao_app) -> None:
    empresa_a, _empresa_b, usuario_a, usuario_b = duas_empresas_com_usuarios

    with fabrica_sessao_app() as sessao:
        definir_contexto_tenant(sessao, str(empresa_a.id))

        visiveis = sessao.execute(text("SELECT id FROM usuarios")).fetchall()
        assert {linha.id for linha in visiveis} == {usuario_a.id}

        tentativa_direta = sessao.execute(
            text("SELECT id FROM usuarios WHERE id = :id"), {"id": str(usuario_b.id)}
        ).fetchall()
        assert tentativa_direta == []
        sessao.rollback()


def test_platform_admin_enxerga_todos_os_tenants(duas_empresas_com_usuarios, fabrica_sessao_app) -> None:
    _empresa_a, _empresa_b, usuario_a, usuario_b = duas_empresas_com_usuarios

    with fabrica_sessao_app() as sessao:
        definir_contexto_tenant(sessao, "", platform_admin=True)

        visiveis = sessao.execute(text("SELECT id FROM usuarios")).fetchall()
        ids_visiveis = {linha.id for linha in visiveis}
        assert usuario_a.id in ids_visiveis
        assert usuario_b.id in ids_visiveis
        sessao.rollback()


def test_sem_contexto_de_tenant_nao_enxerga_nada(duas_empresas_com_usuarios, fabrica_sessao_app) -> None:
    with fabrica_sessao_app() as sessao:
        # Nenhum set_config chamado: simula um bug em que o middleware de
        # tenant não rodou — a RLS deve negar tudo por padrão, não vazar.
        visiveis = sessao.execute(text("SELECT id FROM usuarios")).fetchall()
        assert visiveis == []
        sessao.rollback()
