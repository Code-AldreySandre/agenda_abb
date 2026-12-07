import json
from pathlib import Path
from agenda_abb.domain.contato import Contato
from agenda_abb.domain.exceptions import ContatoNaoEncontradoError
from agenda_abb.structures.arvore_abb import ArvoreABB


class AgendaService:
    """Camada de aplicação que orquestra as operações da agenda sobre a ArvoreABB."""

    def __init__(self, arvore: ArvoreABB | None = None) -> None:
        self._arvore = arvore or ArvoreABB()

    def cadastrar(
        self, nome: str, telefone: str, email: str = "", categoria: str = "Geral"
    ) -> Contato:
        contato = Contato(nome=nome, telefone=telefone, email=email, categoria=categoria)
        self._arvore.inserir(contato)
        return contato

    def buscar_exato(self, nome: str) -> Contato | None:
        return self._arvore.buscar(nome)

    def buscar_por_prefixo(self, prefixo: str) -> list[Contato]:
        termo = prefixo.strip().lower()
        if not termo:
            return self.listar_todos()
        return [c for c in self._arvore.em_ordem() if c.chave.startswith(termo)]

    def listar_todos(self) -> list[Contato]:
        return self._arvore.em_ordem()

    def atualizar(
        self,
        nome: str,
        novo_telefone: str | None = None,
        novo_email: str | None = None,
        nova_categoria: str | None = None,
    ) -> Contato:
        contato = self._arvore.buscar(nome)
        if contato is None:
            raise ContatoNaoEncontradoError(f"Contato '{nome}' não encontrado na agenda.")

        if novo_telefone is not None and novo_telefone.strip():
            contato.telefone = novo_telefone.strip()
        if novo_email is not None:
            contato.email = novo_email.strip()
        if nova_categoria is not None and nova_categoria.strip():
            contato.categoria = nova_categoria.strip()

        return contato

    def remover(self, nome: str) -> None:
        self._arvore.remover(nome)

    def obter_estatisticas(self) -> dict[str, int | bool]:
        return {
            "vazia": self._arvore.esta_vazia(),
            "total_contatos": self._arvore.tamanho(),
            "altura_arvore": self._arvore.altura(),
        }

    def carregar_de_json(self, caminho: str | Path) -> int:
        arquivo = Path(caminho)
        if not arquivo.exists():
            raise FileNotFoundError(f"Arquivo de dados não encontrado: {arquivo}")

        dados = json.loads(arquivo.read_text(encoding="utf-8"))
        inseridos = 0
        for item in dados:
            self.cadastrar(
                nome=item["nome"],
                telefone=item["telefone"],
                email=item.get("email", ""),
                categoria=item.get("categoria", "Geral"),
            )
            inseridos += 1
        return inseridos