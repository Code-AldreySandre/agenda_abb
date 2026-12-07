class AgendaError(Exception):
    """Exceção base para erros de domínio da agenda telefônica."""


class ChaveDuplicadaError(AgendaError):
    """Lançada ao tentar inserir um contato com nome já existente na árvore."""


class ContatoNaoEncontradoError(AgendaError):
    """Lançada ao tentar operar sobre um contato inexistente na árvore."""