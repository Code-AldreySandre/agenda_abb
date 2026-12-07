import pytest
from agenda_abb.domain.contato import Contato
from agenda_abb.domain.exceptions import ChaveDuplicadaError, ContatoNaoEncontradoError
from agenda_abb.structures.arvore_abb import ArvoreABB


@pytest.fixture
def contatos_exemplo():
    return [
        Contato("Mariana", "9191111-1111"),
        Contato("Bruno", "9192222-2222"),
        Contato("Zeca", "9193333-3333"),
        Contato("Ana", "9194444-4444"),
        Contato("Daniel", "9195555-5555"),
    ]


def test_arvore_inicia_vazia():
    abb = ArvoreABB()
    assert abb.esta_vazia() is True
    assert abb.tamanho() == 0
    assert abb.altura() == -1
    assert abb.em_ordem() == []


def test_inserir_e_buscar_contatos(contatos_exemplo):
    abb = ArvoreABB()
    for contato in contatos_exemplo:
        abb.inserir(contato)

    assert abb.esta_vazia() is False
    assert abb.tamanho() == 5

    encontrado = abb.buscar("BRUNO")
    assert encontrado is not None
    assert encontrado.nome == "Bruno"
    assert encontrado.telefone == "9192222-2222"


def test_buscar_inexistente_retorna_none(contatos_exemplo):
    abb = ArvoreABB()
    for contato in contatos_exemplo:
        abb.inserir(contato)

    assert abb.buscar("Inexistente") is None


def test_inserir_chave_duplicada_lanca_excecao():
    abb = ArvoreABB()
    abb.inserir(Contato("Lucas", "9190000-0001"))

    with pytest.raises(ChaveDuplicadaError):
        abb.inserir(Contato("lucas", "9190000-0002"))


def test_percurso_em_ordem_retorna_alfabetico(contatos_exemplo):
    abb = ArvoreABB()
    for contato in contatos_exemplo:
        abb.inserir(contato)

    nomes_ordenados = [c.nome for c in abb.em_ordem()]
    assert nomes_ordenados == ["Ana", "Bruno", "Daniel", "Mariana", "Zeca"]


def test_remover_em_arvore_vazia_lanca_excecao():
    abb = ArvoreABB()
    with pytest.raises(ContatoNaoEncontradoError):
        abb.remover("Ana")


def test_remover_no_folha(contatos_exemplo):
    abb = ArvoreABB()
    for c in contatos_exemplo:
        abb.inserir(c)

    abb.remover("Ana")
    assert abb.buscar("Ana") is None
    assert [c.nome for c in abb.em_ordem()] == ["Bruno", "Daniel", "Mariana", "Zeca"]


def test_remover_no_com_um_filho():
    abb = ArvoreABB()
    abb.inserir(Contato("Mariana", "1111"))
    abb.inserir(Contato("Bruno", "2222"))
    abb.inserir(Contato("Ana", "3333"))  

    abb.remover("Bruno")
    assert abb.buscar("Bruno") is None
    assert [c.nome for c in abb.em_ordem()] == ["Ana", "Mariana"]


def test_remover_no_com_dois_filhos_e_raiz(contatos_exemplo):
    abb = ArvoreABB()
    for c in contatos_exemplo:
        abb.inserir(c)

    # Mariana é a raiz e possui dois filhos 
    abb.remover("Mariana")
    assert abb.buscar("Mariana") is None
    assert abb.tamanho() == 4
    assert [c.nome for c in abb.em_ordem()] == ["Ana", "Bruno", "Daniel", "Zeca"]