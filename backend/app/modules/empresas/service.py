import uuid
from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.empresas.models import Assinatura, Empresa, Licenca, Plano
from app.modules.empresas.schemas import AssinaturaCriar, EmpresaCriar
from app.shared.errors.exceptions import ConflitoDados, LimiteExcedido, NaoEncontrado


def criar_empresa(sessao: Session, dados: EmpresaCriar) -> Empresa:
    existente = sessao.execute(select(Empresa).where(Empresa.cnpj == dados.cnpj)).scalar_one_or_none()
    if existente is not None:
        raise ConflitoDados(f"Já existe empresa cadastrada com o CNPJ {dados.cnpj}")

    empresa = Empresa(razao_social=dados.razao_social, cnpj=dados.cnpj)
    sessao.add(empresa)
    sessao.flush()
    return empresa


def listar_empresas(sessao: Session) -> list[Empresa]:
    return list(sessao.execute(select(Empresa).order_by(Empresa.razao_social)).scalars())


def alterar_status_empresa(sessao: Session, empresa_id: uuid.UUID, status: str) -> Empresa:
    empresa = sessao.get(Empresa, empresa_id)
    if empresa is None:
        raise NaoEncontrado(f"Empresa {empresa_id} não encontrada")
    empresa.status = status
    sessao.flush()
    return empresa


def criar_assinatura(sessao: Session, dados: AssinaturaCriar) -> Assinatura:
    if sessao.get(Empresa, dados.empresa_id) is None:
        raise NaoEncontrado(f"Empresa {dados.empresa_id} não encontrada")
    if sessao.get(Plano, dados.plano_id) is None:
        raise NaoEncontrado(f"Plano {dados.plano_id} não encontrado")

    assinatura = Assinatura(
        empresa_id=dados.empresa_id,
        plano_id=dados.plano_id,
        ciclo_faturamento=dados.ciclo_faturamento,
    )
    sessao.add(assinatura)
    sessao.flush()
    return assinatura


def obter_assinatura_ativa(sessao: Session, empresa_id: uuid.UUID) -> Assinatura:
    assinatura = sessao.execute(
        select(Assinatura)
        .where(Assinatura.empresa_id == empresa_id, Assinatura.status.in_(("ativa", "trial")))
        .order_by(Assinatura.inicio_em.desc())
        .limit(1)
    ).scalar_one_or_none()
    if assinatura is None:
        raise NaoEncontrado(f"Empresa {empresa_id} não tem assinatura ativa")
    return assinatura


def contar_licencas_ocupadas(sessao: Session, empresa_id: uuid.UUID) -> int:
    return sessao.execute(
        select(func.count())
        .select_from(Licenca)
        .where(
            Licenca.empresa_id == empresa_id,
            Licenca.status == "ativa",
            Licenca.usuario_id.is_not(None),
        )
    ).scalar_one()


def reservar_licenca(
    sessao: Session, empresa_id: uuid.UUID, usuario_id: uuid.UUID | None = None
) -> Licenca:
    """Cria uma licença ativa para a empresa, checando o limite do plano
    quando o modelo é `per_seat`. Planos `per_usage` sem `limite_licencas`
    não restringem quantidade de usuários."""
    assinatura = obter_assinatura_ativa(sessao, empresa_id)
    plano = sessao.get(Plano, assinatura.plano_id)
    if plano is not None and plano.limite_licencas is not None:
        ocupadas = contar_licencas_ocupadas(sessao, empresa_id)
        if usuario_id is not None and ocupadas >= plano.limite_licencas:
            raise LimiteExcedido(
                f"Limite de {plano.limite_licencas} licenças atingido para esta empresa"
            )

    licenca = Licenca(
        empresa_id=empresa_id,
        assinatura_id=assinatura.id,
        usuario_id=usuario_id,
        ocupada_em=datetime.now(UTC) if usuario_id else None,
    )
    sessao.add(licenca)
    sessao.flush()
    return licenca
