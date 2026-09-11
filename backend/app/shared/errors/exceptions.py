class ErroDominio(Exception):
    """Erro de regra de negócio — routers traduzem para status HTTP."""


class NaoEncontrado(ErroDominio):
    """Entidade solicitada não existe (ou não é visível para o tenant atual)."""


class NaoAutorizado(ErroDominio):
    """Usuário autenticado não tem role/permissão para a ação."""


class LimiteExcedido(ErroDominio):
    """Ação violaria um limite do plano (ex.: licenças disponíveis)."""


class ConflitoDados(ErroDominio):
    """Ação violaria uma regra de unicidade/estado (ex.: CNPJ já cadastrado)."""
