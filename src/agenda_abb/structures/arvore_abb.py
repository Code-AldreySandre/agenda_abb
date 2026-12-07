from agenda_abb.domain.contato import Contato
from agenda_abb.domain.exceptions import ChaveDuplicadaError, ContatoNaoEncontradoError
from agenda_abb.structures.no_abb import NoABB


class ArvoreABB:
    """Implementação explícita de uma Árvore Binária de Busca (ABB) para contatos."""

    def __init__(self) -> None:
        self._raiz: NoABB | None = None
        self._total_nos: int = 0

    def esta_vazia(self) -> bool:
        return self._raiz is None

    def tamanho(self) -> int:
        return self._total_nos

    def altura(self) -> int:
        """Retorna a altura da árvore (-1 se vazia, 0 se possuir apenas a raiz)."""
        return self._calcular_altura(self._raiz)

    def _calcular_altura(self, no: NoABB | None) -> int:
        if no is None:
            return -1
        return 1 + max(
            self._calcular_altura(no.esquerda),
            self._calcular_altura(no.direita),
        )

    def inserir(self, contato: Contato) -> None:
        self._raiz = self._inserir_recursivo(self._raiz, contato)
        self._total_nos += 1

    def _inserir_recursivo(self, no: NoABB | None, contato: Contato) -> NoABB:
        if no is None:
            return NoABB(contato=contato)

        if contato.chave < no.contato.chave:
            no.esquerda = self._inserir_recursivo(no.esquerda, contato)
        elif contato.chave > no.contato.chave:
            no.direita = self._inserir_recursivo(no.direita, contato)
        else:
            raise ChaveDuplicadaError(f"Já existe um contato cadastrado com o nome '{contato.nome}'.")

        return no

    def buscar(self, nome: str) -> Contato | None:
        chave = nome.strip().lower()
        return self._buscar_recursivo(self._raiz, chave)

    def _buscar_recursivo(self, no: NoABB | None, chave: str) -> Contato | None:
        if no is None:
            return None
        if chave == no.contato.chave:
            return no.contato
        if chave < no.contato.chave:
            return self._buscar_recursivo(no.esquerda, chave)
        return self._buscar_recursivo(no.direita, chave)

    def em_ordem(self) -> list[Contato]:
        """Percorre a ABB em-ordem (E-R-D), retornando os contatos em ordem alfabética."""
        resultado: list[Contato] = []
        self._percorrer_em_ordem(self._raiz, resultado)
        return resultado

    def _percorrer_em_ordem(self, no: NoABB | None, acumulador: list[Contato]) -> None:
        if no is None:
            return
        self._percorrer_em_ordem(no.esquerda, acumulador)
        acumulador.append(no.contato)
        self._percorrer_em_ordem(no.direita, acumulador)

    def remover(self, nome: str) -> None:
        chave = nome.strip().lower()
        self._raiz = self._remover_recursivo(self._raiz, chave)
        self._total_nos -= 1

    def _remover_recursivo(self, no: NoABB | None, chave: str) -> NoABB | None:
        if no is None:
            raise ContatoNaoEncontradoError(f"Contato '{chave}' não encontrado na agenda.")

        if chave < no.contato.chave:
            no.esquerda = self._remover_recursivo(no.esquerda, chave)
        elif chave > no.contato.chave:
            no.direita = self._remover_recursivo(no.direita, chave)
        else:
            # Caso1: Nó folha sem filhos
            if no.esquerda is None and no.direita is None:
                return None

            # Caso2: Nó com apenas 1 filho
            if no.esquerda is None:
                return no.direita
            if no.direita is None:
                return no.esquerda

            # caso3: Nó com 2 filhos: substitui pelo sucessor em-ordem 
            sucessor = self._encontrar_menor(no.direita)
            no.contato = sucessor.contato
            no.direita = self._remover_recursivo(no.direita, sucessor.contato.chave)

        return no

    def _encontrar_menor(self, no: NoABB) -> NoABB:
        atual = no
        while atual.esquerda is not None:
            atual = atual.esquerda
        return atual