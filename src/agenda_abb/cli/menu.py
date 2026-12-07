from pathlib import Path
from agenda_abb.domain.contato import Contato
from agenda_abb.domain.exceptions import AgendaError
from agenda_abb.services.agenda_service import AgendaService

CAMINHO_PADRAO_JSON = Path(__file__).resolve().parents[3] / "data" / "contatos_iniciais.json"


def _exibir_contato(contato: Contato) -> None:
    email_str = contato.email if contato.email else "—"
    print(
        f"  • {contato.nome} | Tel: {contato.telefone} | "
        f"E-mail: {email_str} | Categoria: [{contato.categoria}]"
    )


def _exibir_menu() -> None:
    print("\n" + "=" * 54)
    print(" Baiuca Agenda ABB")
    print("=" * 54)
    print("  1. Cadastrar contato")
    print("  2. Buscar contato por nome exato (O(log n) médio)")
    print("  3. Buscar contatos por prefixo")
    print("  4. Listar todos em ordem alfabética (Percurso Em-Ordem)")
    print("  5. Atualizar telefone / e-mail / categoria")
    print("  6. Remover contato")
    print("  7. Exibir estatísticas da ABB (Total de nós e Altura)")
    print("  8. Carregar base de demonstração (JSON)")
    print("  0. Sair")
    print("=" * 54)


def executar_cli() -> None:
    service = AgendaService()

    while True:
        _exibir_menu()
        opcao = input("Escolha uma opção: ").strip()

        try:
            if opcao == "1":
                nome = input("Nome: ")
                telefone = input("Telefone: ")
                email = input("E-mail (opcional): ")
                categoria = input("Categoria (padrão: Geral): ")
                contato = service.cadastrar(nome, telefone, email, categoria)
                print(f"\n[OK] Contato '{contato.nome}' inserido na ABB.")

            elif opcao == "2":
                nome = input("Digite o nome exato: ")
                contato = service.buscar_exato(nome)
                if contato is None:
                    print(f"\n[AVISO] Nenhum contato encontrado com o nome '{nome.strip()}'.")
                else:
                    print("\nContato encontrado:")
                    _exibir_contato(contato)

            elif opcao == "3":
                prefixo = input("Digite as iniciais do nome: ")
                resultados = service.buscar_por_prefixo(prefixo)
                if not resultados:
                    print("\n[AVISO] Nenhum contato corresponde ao prefixo informado.")
                else:
                    print(f"\n{len(resultados)} contato(s) encontrado(s):")
                    for c in resultados:
                        _exibir_contato(c)

            elif opcao == "4":
                contatos = service.listar_todos()
                if not contatos:
                    print("\n[AVISO] A agenda está vazia.")
                else:
                    print(f"\nContatos em ordem alfabética ({len(contatos)}):")
                    for c in contatos:
                        _exibir_contato(c)

            elif opcao == "5":
                nome = input("Nome do contato a atualizar: ")
                novo_tel = input("Novo telefone (Enter para manter): ")
                novo_email = input("Novo e-mail (Enter para manter): ")
                nova_cat = input("Nova categoria (Enter para manter): ")

                atualizado = service.atualizar(
                    nome=nome,
                    novo_telefone=novo_tel if novo_tel.strip() else None,
                    novo_email=novo_email if novo_email.strip() else None,
                    nova_categoria=nova_cat if nova_cat.strip() else None,
                )
                print(f"\n[OK] Contato '{atualizado.nome}' atualizado com sucesso.")

            elif opcao == "6":
                nome = input("Nome do contato a remover: ")
                service.remover(nome)
                print(f"\n[OK] Contato '{nome.strip()}' removido da ABB.")

            elif opcao == "7":
                stats = service.obter_estatisticas()
                print("\n--- Métricas Estruturais da ABB ---")
                print(f"  • Árvore vazia : {'Sim' if stats['vazia'] else 'Não'}")
                print(f"  • Total de nós : {stats['total_contatos']}")
                print(f"  • Altura atual : {stats['altura_arvore']}")

            elif opcao == "8":
                qtd = service.carregar_de_json(CAMINHO_PADRAO_JSON)
                print(f"\n[OK] {qtd} contatos de demonstração carregados na ABB.")

            elif opcao == "0":
                print("\nEncerrando a agenda. Até mais!")
                break

            else:
                print("\n[ERRO] Opção inválida. Tente novamente.")

        except (AgendaError, ValueError, FileNotFoundError) as erro:
            print(f"\n[ERRO] {erro}")


if __name__ == "__main__":
    executar_cli()