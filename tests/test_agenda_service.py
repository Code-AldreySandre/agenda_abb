import pytest
from agenda_abb.domain.exceptions import ChaveDuplicadaError, ContatoNaoEncontradoError
from agenda_abb.services.agenda_service import AgendaService


def test_cadastrar_e_buscar_por_prefixo():
    service = AgendaService()
    service.cadastrar("Ana Clara", "9191111-1111")
    service.cadastrar("Ana Beatriz", "9192222-2222")
    service.cadastrar("Bruno", "9193333-3333")

    resultados = service.buscar_por_prefixo("ana")
    assert [c.nome for c in resultados] == ["Ana Beatriz", "Ana Clara"]


def test_atualizar_contato_existente():
    service = AgendaService()
    service.cadastrar("Carlos", "9190000-0000", email="antigo@email.com")

    atualizado = service.atualizar("CARLOS", novo_telefone="9199999-9999", nova_categoria="VIP")
    assert atualizado.telefone == "9199999-9999"
    assert atualizado.email == "antigo@email.com"
    assert atualizado.categoria == "VIP"


def test_atualizar_contato_inexistente_lanca_excecao():
    service = AgendaService()
    with pytest.raises(ContatoNaoEncontradoError):
        service.atualizar("Inexistente", novo_telefone="9190000-0000")


def test_carregar_dados_json(tmp_path):
    arquivo = tmp_path / "teste.json"
    arquivo.write_text(
        '[{"nome": "Zelia", "telefone": "1111"}, {"nome": "Artur", "telefone": "2222"}]',
        encoding="utf-8",
    )

    service = AgendaService()
    total = service.carregar_de_json(arquivo)

    assert total == 2
    assert [c.nome for c in service.listar_todos()] == ["Artur", "Zelia"]

    with pytest.raises(ChaveDuplicadaError):
        service.carregar_de_json(arquivo)