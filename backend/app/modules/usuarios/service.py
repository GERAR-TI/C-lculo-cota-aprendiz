import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.empresas.service import reservar_licenca
from app.modules.usuarios.models import Usuario
from app.modules.usuarios.schemas import UsuarioConvidar
from app.shared.errors.exceptions import ConflitoDados, NaoEncontrado


def convidar_usuario(sessao: Session, empresa_id: uuid.UUID, dados: UsuarioConvidar) -> Usuario:
    existente = sessao.execute(select(Usuario).where(Usuario.email == dados.email)).scalar_one_or_none()
    if existente is not None:
        raise ConflitoDados(f"Já existe usuário cadastrado com o e-mail {dados.email}")

    # Fase 2: o id/cognito_sub vem do retorno real de `AdminCreateUser` no
    # Cognito — localmente (sem Cognito) geramos um id de desenvolvimento.
    novo_id = uuid.uuid4()
    usuario = Usuario(
        id=novo_id,
        empresa_id=empresa_id,
        cognito_sub=str(novo_id),
        email=dados.email,
        nome=dados.nome,
        role=dados.role,
        status="convidado",
    )
    sessao.add(usuario)
    sessao.flush()

    # Levanta LimiteExcedido antes do commit se a empresa não tem licença
    # disponível — a criação do usuário acima fica pendente na transação e
    # é desfeita pelo rollback que o router faz ao capturar o erro.
    reservar_licenca(sessao, empresa_id, usuario_id=usuario.id)
    return usuario


def listar_usuarios_da_empresa(sessao: Session) -> list[Usuario]:
    # Sem filtro manual por empresa_id: a RLS já restringe ao tenant da
    # sessão atual (ver shared/middlewares/tenant_context.py).
    return list(sessao.execute(select(Usuario).order_by(Usuario.nome)).scalars())


def alterar_status_usuario(sessao: Session, usuario_id: uuid.UUID, status: str) -> Usuario:
    usuario = sessao.get(Usuario, usuario_id)
    if usuario is None:
        raise NaoEncontrado(f"Usuário {usuario_id} não encontrado")
    usuario.status = status
    sessao.flush()
    return usuario
