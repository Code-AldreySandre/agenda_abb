# Agenda Telefônica com Árvore Binária de Busca (ABB)

Projeto desenvolvido para a disciplina de **Estruturas de Dados** (Prof. Lídio Campos), com o objetivo de aplicar uma **Árvore Binária de Busca (ABB)** implementada do zero na resolução de um problema prático: o gerenciamento eficiente de uma agenda telefônica com busca rápida e listagem alfabética nativa.

## 1. Definição do Problema e Justificativa Técnica

### O Problema

Em uma agenda telefônica, as duas operações mais frequentes realizadas pelo usuário são:

1. **Localizar um contato específico pelo nome** (para realizar uma ligação, atualizar dados ou remover o registro).
2. **Visualizar todos os contatos em ordem alfabética**.

Estruturas lineares simples (como listas ou arrays não ordenados) exigem busca sequencial com custo $O(n)$ e demandam algoritmos de ordenação ($O(n \log n)$) a cada listagem. Por outro lado, arrays ordenados oferecem busca binária em $O(\log n)$, mas penalizam inserções e remoções com deslocamento de elementos em $O(n)$.

### Por que Árvore Binária de Busca (ABB)?

A **ABB** equilibra essas operações ao organizar os registros hierarquicamente a partir de uma chave de comparação (neste projeto, o **nome normalizado do contato**):

* **Propriedade fundamental:** Para qualquer nó $N$, todos os contatos na subárvore esquerda possuem chaves menores ($\text{chave} < N.\text{chave}$), e todos os contatos na subárvore direita possuem chaves maiores ($\text{chave} > N.\text{chave}$).
* **Listagem alfabética natural:** O percurso **em-ordem (in-order)** recupera todos os contatos já ordenados alfabeticamente em tempo linear $O(n)$, sem necessidade de ordenação posterior.
* **Análise de Complexidade:**

| Operação | Caso Médio (Árvore Balanceada) | Pior Caso (Árvore Degenerada) | Observação Técnica |
| :--- | :--- | :--- | :--- |
| **Inserção** | $O(\log n)$ | $O(n)$ | Compara chaves descendo pela árvore até encontrar posição nula. |
| **Busca** | $O(\log n)$ | $O(n)$ | Descarta metade da subárvore restante a cada comparação. |
| **Remoção** | $O(\log n)$ | $O(n)$ | Trata 3 casos: folha, 1 filho ou 2 filhos (via sucessor em-ordem). |
| **Listagem (`em_ordem`)** | $O(n)$ | $O(n)$ | Visita todos os $n$ nós exatamente uma vez (Esquerda $\rightarrow$ Raiz $\rightarrow$ Direita). |
| **Altura da Árvore** | $O(\log n)$ | $O(n)$ | Degenera em lista encadeada se os nomes forem inseridos já ordenados. |

> **Limitação conhecida e evolução:** Como a ABB clássica não realiza rotações de auto-balanceamento, a inserção de contatos em ordem estritamente alfabética (`Ana`, `Bruno`, `Carlos`...) faz a árvore degenerar para altura $n - 1$. Em cenários de produção, a evolução natural seria migrar para uma **Árvore AVL** ou **Rubro-Negra**, além de combinar uma **Tabela Hash** auxiliar caso seja necessária busca em $O(1)$ pelo número de telefone.

## 2. Arquitetura e Funcionamento dos Módulos

O projeto segue uma arquitetura em camadas dentro do padrão `src/` layout do Python, isolando a estrutura de dados pura das regras de negócio e da interface de linha de comando:

```text
agenda-abb/
├── pyproject.toml               # Configuração do Poetry, Python 3.12, Pytest e script CLI
├── poetry.lock                  # Arquivo de trava das dependências
├── README.md                    # Documentação técnica e guia de uso
├── data/
│   └── contatos_iniciais.json   # Base de dados fictícios para demonstração
├── src/
│   └── agenda_abb/
│       ├── domain/              # Entidades e exceções de negócio
│       │   ├── contato.py
│       │   └── exceptions.py
│       ├── structures/          # Implementação pura da Árvore Binária de Busca
│       │   ├── no_abb.py
│       │   └── arvore_abb.py
│       ├── services/            # Regras da agenda, filtros e persistência
│       │   └── agenda_service.py
│       └── cli/                 # Interface interativa de terminal
│           └── menu.py
└── tests/                       # Suíte de testes automatizados (TDD com Pytest)
    ├── test_contato.py
    ├── test_arvore_abb.py
    └── test_agenda_service.py
```

### Detalhamento por Camada

#### 1. `domain/` (Modelo e Regras de Integridade)

* **`contato.py`**: Define a `@dataclass` `Contato` (`nome`, `telefone`, `email`, `categoria`). No método `__post_init__`, higieniza espaços em branco e valida que `nome` e `telefone` não sejam vazios. Expõe a propriedade `chave` (`self.nome.lower()`), garantindo que buscas e inserções sejam *case-insensitive* (ex.: `"Lucas"` e `"lucas"` mapeiam para a mesma chave).
* **`exceptions.py`**: Define exceções semânticas (`AgendaError`, `ChaveDuplicadaError`, `ContatoNaoEncontradoError`) para tratar casos-limite sem acoplar mensagens de terminal dentro da estrutura de dados.

#### 2. `structures/` (Coração da Estrutura de Dados)

* **`no_abb.py`**: Representa o nó unitário da árvore (`NoABB`), armazenando a referência para um objeto `Contato` e os ponteiros `esquerda` e `direita` (`NoABB | None`).
* **`arvore_abb.py`**: Implementa a classe `ArvoreABB` integralmente do zero:
  * `inserir(contato)`: Insere recursivamente na subárvore esquerda ou direita; lança `ChaveDuplicadaError` se a chave já existir.
  * `buscar(nome)`: Realiza busca binária recursiva pela chave normalizada, retornando o `Contato` ou `None`.
  * `em_ordem()`: Executa a travessia *in-order* (`esquerda -> raiz -> direita`), devolvendo uma lista ordenada alfabeticamente.
  * `remover(nome)`: Remove um nó preservando a propriedade da ABB nos três casos clássicos:
    1. **Nó folha:** Remove a referência diretamente (`None`).
    2. **Nó com 1 filho:** Promove o único filho (esquerdo ou direito) para o lugar do nó removido.
    3. **Nó com 2 filhos:** Localiza o **sucessor em-ordem** (menor nó da subárvore direita via `_encontrar_menor`), copia seus dados para o nó atual e remove o sucessor duplicado na subárvore direita.
  * `altura()`, `tamanho()` e `esta_vazia()`: Métricas estruturais que permitem inspecionar o fator de crescimento e eventual desbalanceamento da árvore em tempo de execução.

#### 3. `services/` (Orquestração da Aplicação)

* **`agenda_service.py`**: Encapsula a `ArvoreABB` e oferece operações de alto nível para o usuário final, como atualização de telefone/e-mail/categoria, busca por prefixo (ex.: listar todos os contatos que começam com `"Ma"`) e carregamento de lotes de contatos a partir de arquivos JSON.

#### 4. `cli/` (Interface de Demonstração)

* **`menu.py`**: Menu interativo em terminal que permite cadastrar, buscar, listar em ordem alfabética, remover contatos, carregar a massa de testes e visualizar a altura e a quantidade de nós da ABB ao vivo.

## 3. Instalação e Execução

### Pré-requisitos

* **Python 3.12+**
* **Poetry** (gerenciador de dependências e ambientes virtuais)

### Passo 1: Clonar e instalar o ambiente

```bash
git clone <URL_DO_REPOSITORIO>
cd agenda-abb
poetry install
```

### Passo 2: Iniciar a aplicação

Você pode iniciar a agenda diretamente pelo comando configurado no `pyproject.toml`:

```bash
poetry run agenda
```

Alternativamente, caso prefira executar o módulo Python diretamente:

```bash
poetry run python -m agenda_abb.cli.menu
```

## 4. Guia de Uso da Aplicação (CLI)

Ao iniciar o sistema, será exibido um menu interativo no terminal com 9 opções numeradas:

```text
======================================================
       AGENDA TELEFÔNICA — ÁRVORE BINÁRIA DE BUSCA
======================================================
  1. Cadastrar contato
  2. Buscar contato por nome exato (O(log n) médio)
  3. Buscar contatos por prefixo
  4. Listar todos em ordem alfabética (Percurso Em-Ordem)
  5. Atualizar telefone / e-mail / categoria
  6. Remover contato
  7. Exibir estatísticas da ABB (Total de nós e Altura)
  8. Carregar base de demonstração (JSON)
  0. Sair
======================================================
```

### Descrição das Funcionalidades

* **Opção 1 — Cadastrar contato:** Solicita `Nome`, `Telefone` (obrigatórios), `E-mail` e `Categoria` (opcionais; caso a categoria fique em branco, assume `"Geral"`). Se já existir um contato com o mesmo nome (independentemente de maiúsculas/minúsculas), o sistema bloqueia a operação e exibe uma mensagem de erro de chave duplicada.
* **Opção 2 — Buscar contato por nome exato:** Realiza a busca binária na ABB pelo nome completo informado e exibe os dados do contato, caso exista.
* **Opção 3 — Buscar contatos por prefixo:** Solicita as letras iniciais (ex.: `"An"` ou `"Ma"`) e retorna todos os contatos correspondentes já ordenados alfabeticamente. Se deixado em branco, lista toda a agenda.
* **Opção 4 — Listar todos em ordem alfabética:** Executa o percurso **em-ordem** na árvore e imprime todos os registros cadastrados de A a Z.
* **Opção 5 — Atualizar telefone / e-mail / categoria:** Localiza um contato existente pelo nome e permite alterar seus atributos secundários. Pressionar `Enter` sem digitar nada mantém o valor atual do campo.
* **Opção 6 — Remover contato:** Remove o contato da árvore tratando automaticamente nós folha, nós com um filho e nós com dois filhos (substituindo pelo sucessor em-ordem).
* **Opção 7 — Exibir estatísticas da ABB:** Mostra se a árvore está vazia, o total de nós inseridos e a **altura atual** da árvore — útil para demonstrar o impacto da ordem de inserção na estrutura.
* **Opção 8 — Carregar base de demonstração (JSON):** Importa automaticamente 6 contatos fictícios do arquivo `data/contatos_iniciais.json` dispostos em ordem não alfabética (`Mariana`, `Bruno`, `Zeca`, `Ana`, `Daniel`, `Paula`), permitindo testar imediatamente buscas, listagens e remoções sem precisar digitar manualmente.
* **Opção 0 — Sair:** Encerra a execução da aplicação.

### Roteiro Rápido para Demonstração

1. Inicie o programa com `poetry run agenda`.
2. Escolha a opção **`8`** para carregar os 6 contatos iniciais.
3. Escolha a opção **`7`** para verificar que a árvore possui `6` nós e altura `2` (árvore bem distribuída).
4. Escolha a opção **`4`** para comprovar que a listagem sai em ordem alfabética (`Ana Beatriz` até `Zeca Neves`), mesmo tendo sido inserida fora de ordem.
5. Tente cadastrar novamente `"Mariana Costa"` na opção **`1`** para demonstrar o tratamento de **chave duplicada**.
6. Remova `"Mariana Costa"` (que é a raiz e possui dois filhos) na opção **`6`** e liste novamente na opção **`4`** para evidenciar a integridade da ABB após substituição pelo sucessor em-ordem.

## 5. Testes Automatizados e Metodologia TDD

O projeto foi desenvolvido seguindo o ciclo **TDD (Test-Driven Development — Red $\rightarrow$ Green $\rightarrow$ Refactor)** com **Pytest**, garantindo cobertura sobre casos normais e casos-limite exigidos:

* Inicialização de árvore vazia (`altura == -1`, `tamanho == 0`).
* Tentativa de inserção de chaves duplicadas (`ChaveDuplicadaError`).
* Busca e remoção em árvore vazia ou com nomes inexistentes (`ContatoNaoEncontradoError`).
* Integridade do percurso `em_ordem()` após múltiplas inserções fora de ordem.
* Remoção de nó folha, nó com 1 filho (esquerdo/direito) e nó com 2 filhos (incluindo remoção da raiz).
* Operações de serviço: busca por prefixo, atualização parcial de dados e carga de arquivos JSON.

Para executar toda a suíte de testes:

```bash
poetry run pytest -v
```