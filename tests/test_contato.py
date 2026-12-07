import pytest
from agenda_abb.domain.contato import Contato


def test_criar_contato_valido():
    contato = Contato(nome="  Ana Silva  ", telefone="(91) 98888-7777", email="ana@ufpa.br")
    assert contato.nome == "Ana Silva"
    assert contato.telefone == "(91) 98888-7777"
    assert contato.chave == "ana silva"


def test_contato_chave_case_insensitive():
    c1 = Contato(nome="Carlos", telefone="1111-1111")
    c2 = Contato(nome="CARLOS", telefone="2222-2222")
    assert c1.chave == c2.chave


@pytest.mark.parametrize("nome_invalido", ["", "   "])
def test_contato_sem_nome_deve_falhar(nome_invalido):
    with pytest.raises(ValueError, match="nome"):
        Contato(nome=nome_invalido, telefone="98888-0000")


@pytest.mark.parametrize("telefone_invalido", ["", "   "])
def test_contato_sem_telefone_deve_falhar(telefone_invalido):
    with pytest.raises(ValueError, match="telefone"):
        Contato(nome="João", telefone=telefone_invalido)