from dataclasses import dataclass


@dataclass
class Contato:
    nome: str
    telefone: str
    email: str = ""
    categoria: str = "Geral"

    def __post_init__(self) -> None:
        self.nome = self.nome.strip()
        self.telefone = self.telefone.strip()
        self.email = self.email.strip()
        self.categoria = self.categoria.strip() or "Geral"

        if not self.nome:
            raise ValueError("O campo 'nome' é obrigatório e não pode ser vazio.")
        if not self.telefone:
            raise ValueError("O campo 'telefone' é obrigatório e não pode ser vazio.")

    @property
    def chave(self) -> str:
        """Chave normalizada utilizada para comparação na Árvore Binária de Busca."""
        return self.nome.lower()