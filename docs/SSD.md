# FinanEasy — Documento de Especificação de Software (SSD)
**Disciplina:** Programação Web | **Instituição:** Centro Universitário UNICEPLAC  
**Curso:** Análise e Desenvolvimento de Sistemas (4º Semestre - Turma 4ºA Noturno)  
**Professor:** Romes | **Data de Versão:** Novembro/2026 | **Versão:** 1.0 (MVP)

---

## 1. Identificação do Projeto e Equipe

| Integrante | Matrícula | Função Principal | Responsabilidades |
| :--- | :--- | :--- | :--- |
| **Gabriel Gustavo Melo dos Santos** | 0023968 | Líder & Banco de Dados | Modelagem de dados, arquitetura relacional, governança do projeto |
| **Maria Júlia Tomáz** | 0017976 | Dev Back-end | Implementação da API FastAPI, regras de negócio e validações Pydantic |
| **Samuel José dos Santos** | 0024119 | Dev Back-end | Autenticação JWT, endpoints de receitas/gastos/caixinhas e integração ORM |
| **Oséias Rodrigues Franco** | 0023506 | Dev Front-end | Estrutura HTML5, estilização Bootstrap/CSS e consumo da API via JS |
| **Karina Vitória Souza Gontijo** | 0024525 | Design / UX | Identidade visual, paleta de cores, tipografia e ergonomia visual |
| **João Victor Morais Silveira** | 0024687 | Acessibilidade | Conformidade WCAG 2.1 (contraste, navegação teclado, semântica e leitor de tela) |
| **Bhruno Miranda Dourado** | 0024829 | Testes / QA | Validação de endpoints, testes funcionais, consistência de saldo e cenários de erro |

---

## 2. Visão Geral da Solução e Arquitetura

O **FinanEasy** é uma aplicação web voltada para controle e organização financeira pessoal. A solução permite registrar receitas e despesas, acompanhar o saldo consolidado, monitorar metas financeiras e reservar economias em caixinhas.

### 2.1 Arquitetura em Camadas
```text
[ Cliente Web: Navegador Desktop / Mobile ]
      │ (HTML5 semântico, CSS3 / Bootstrap, JS assíncrono - Fetch API)
      ▼ HTTP / JSON (RESTful)
[ Servidor Back-end: FastAPI (Python) ]
      │ (Auth JWT, Pydantic Schemas, Serviços de Negócio & Cálculos)
      ▼ ORM (SQLAlchemy 2.0 / Alembic)
[ Banco de Dados Relacional: PostgreSQL / SQLite em desenvolvimento ]
```

---

## 3. Diagramas de Sequência do Sistema (SSD)

### SSD 01 — Cadastro e Autenticação de Usuário
```mermaid
sequenceDiagram
    autonumber
    actor U as Usuário
    participant F as Front-end (Navegador)
    participant B as Back-end (FastAPI)
    participant D as Banco de Dados

    U->>F: Preenche formulário de Login (email, senha)
    F->>B: POST /api/auth/login {email, password}
    B->>D: Consulta usuário por email
    D-->>B: Retorna dados do usuário com hash da senha
    B->>B: Valida hash da senha (bcrypt/passlib)
    alt Credenciais Válidas
        B-->>F: HTTP 200 OK {access_token, token_type: "bearer", user: {...}}
        F->>F: Armazena token e redireciona para Dashboard
        F-->>U: Exibe tela principal (Dashboard) com feedback positivo
    else Credenciais Inválidas
        B-->>F: HTTP 401 Unauthorized {detail: "E-mail ou senha incorretos"}
        F-->>U: Exibe mensagem de erro acessível (role="alert")
    end
```

### SSD 02 — Registro de Movimentação Financeira (Receita / Despesa)
```mermaid
sequenceDiagram
    autonumber
    actor U as Usuário
    participant F as Front-end (Navegador)
    participant B as Back-end (FastAPI)
    participant D as Banco de Dados

    U->>F: Clica em "Nova Transação" e preenche campos (tipo, valor, data, categoria, descrição)
    U->>F: Submete formulário
    F->>B: POST /api/transactions (Header: Bearer Token) {type, amount, date, category_id, description}
    B->>B: Valida campos obrigatórios (RN01) e token do usuário
    B->>D: INSERT INTO transactions (...)
    D-->>B: Confirma inserção com ID gerado
    B->>D: Recalcula totais e saldo do usuário (RN02, RN03, RN04)
    D-->>B: Retorna resumo atualizado
    B-->>F: HTTP 201 Created {transaction, updated_summary: {total_income, total_expense, balance}}
    F->>F: Atualiza tabela de transações e cards de resumo
    F-->>U: Exibe notificação de sucesso e atualiza saldo
```

### SSD 03 — Criação e Acompanhamento de Metas Financeiras
```mermaid
sequenceDiagram
    autonumber
    actor U as Usuário
    participant F as Front-end (Navegador)
    participant B as Back-end (FastAPI)
    participant D as Banco de Dados

    U->>F: Acessa aba "Metas" e preenche nova meta (nome, valor_alvo, valor_atual, prazo)
    F->>B: POST /api/goals {name, target_amount, current_amount, deadline}
    B->>D: INSERT INTO goals (...)
    D-->>B: Registro gravado com sucesso
    B-->>F: HTTP 201 Created {goal}
    F->>F: Renderiza card da meta com barra de progresso percentual
    F-->>U: Apresenta meta cadastrada com progresso visual e textual
```

### SSD 04 — Reserva em Caixinhas
```mermaid
sequenceDiagram
    autonumber
    actor U as Usuário
    participant F as Front-end (Navegador)
    participant B as Back-end (FastAPI)
    participant D as Banco de Dados

    U->>F: Preenche "Nova Caixinha" (nome/descrição, valor inicial guardado)
    F->>B: POST /api/savings-boxes {name, description, saved_amount}
    B->>D: INSERT INTO savings_boxes (...)
    D-->>B: Registro confirmado
    B-->>F: HTTP 201 Created {savings_box}
    F->>F: Adiciona card da caixinha com saldo guardado
    F-->>U: Exibe caixinha disponível para aporte ou resgate
```

---

## 4. Modelo de Dados Relacional (DER)

### 4.1 Diagrama Entidade-Relacionamento
```mermaid
erDiagram
    USERS ||--o{ CATEGORIES : "possui"
    USERS ||--o{ TRANSACTIONS : "registra"
    USERS ||--o{ GOALS : "define"
    USERS ||--o{ SAVINGS_BOXES : "guarda"
    CATEGORIES ||--o{ TRANSACTIONS : "classifica"

    USERS {
        int id PK
        string name
        string email UK
        string hashed_password
        datetime created_at
    }

    CATEGORIES {
        int id PK
        int user_id FK "nullable para categorias padrão globais"
        string name
        string type "income / expense"
        string color
    }

    TRANSACTIONS {
        int id PK
        int user_id FK
        int category_id FK
        string type "income ou expense"
        float amount
        date transaction_date
        string description
        datetime created_at
    }

    GOALS {
        int id PK
        int user_id FK
        string name
        float target_amount
        float current_amount
        date deadline
        datetime created_at
    }

    SAVINGS_BOXES {
        int id PK
        int user_id FK
        string name
        string description
        float saved_amount
        datetime created_at
    }
```

---

## 5. Especificação dos Endpoints RESTful (API Contract)

### 5.1 Autenticação (`/api/auth`)
- `POST /api/auth/register`: Cria um novo usuário com nome, e-mail e senha. Senha armazenada com hash seguro (bcrypt).
- `POST /api/auth/login`: Autentica o usuário com e-mail e senha, retornando o token JWT.
- `GET /api/auth/me`: Retorna dados do usuário logado (requer Bearer token).

### 5.2 Categorias (`/api/categories`)
- `GET /api/categories`: Lista categorias de receitas e despesas (padrão do sistema + personalizadas).
- `POST /api/categories`: Cria nova categoria personalizada.

### 5.3 Transações (`/api/transactions`)
- `GET /api/transactions`: Lista movimentações com filtros por período (mês, ano, tipo, categoria).
- `POST /api/transactions`: Cadastra nova receita ou despesa.
- `GET /api/transactions/{id}`: Detalhes de uma transação.
- `PUT /api/transactions/{id}`: Atualiza uma transação existente.
- `DELETE /api/transactions/{id}`: Exclui uma transação (RN05: remove do cálculo de saldo).
- `GET /api/transactions/summary`: Retorna resumo consolidado (`total_income`, `total_expense`, `balance`, agrupado por categorias e período).

### 5.4 Metas (`/api/goals`)
- `GET /api/goals`: Lista metas do usuário logado com cálculo de percentual concluído.
- `POST /api/goals`: Cria nova meta.
- `PUT /api/goals/{id}`: Atualiza meta ou adiciona progresso ao valor atual.
- `DELETE /api/goals/{id}`: Exclui meta cadastrada.

### 5.5 Caixinhas (`/api/savings-boxes`)
- `GET /api/savings-boxes`: Lista caixinhas e montantes guardados.
- `POST /api/savings-boxes`: Cria nova caixinha.
- `POST /api/savings-boxes/{id}/deposit`: Adiciona valor guardado.
- `POST /api/savings-boxes/{id}/withdraw`: Retira valor guardado.
- `DELETE /api/savings-boxes/{id}`: Exclui caixinha.

---

## 6. Regras de Negócio e Validações

- **RN01 (Campos Obrigatórios):** Qualquer receita ou despesa deve ter valor positivo maior que zero (`amount > 0`), data válida e categoria associada.
- **RN02 (Cálculo de Saldo):** Saldo = $\sum(\text{Receitas}) - \sum(\text{Despesas})$.
- **RN03 (Contabilização de Gastos):** Toda despesa confirmada incrementa o totalizador de gastos do período.
- **RN04 (Contabilização de Receitas):** Toda receita confirmada incrementa o totalizador de receitas do período.
- **RN05 (Consistência na Exclusão):** Ao excluir um registro de receita ou despesa, os totalizadores e o saldo são recalculados imediatamente.
- **RN06 (Isolamento de Dados - LGPD):** Todo registro pertence obrigatoriamente a um `user_id`. O usuário só pode visualizar, editar ou excluir registros vinculados ao seu próprio ID.

---

## 7. Diretrizes de Acessibilidade (WCAG 2.1 Nível AA)

- **Contraste Mínimo:** Todos os textos contra o fundo devem respeitar a proporção mínima de 4,5:1.
- **Navegação por Teclado:** Teclas `Tab`, `Shift+Tab`, `Enter` e `Space` devem permitir navegar e acionar todos os formulários e botões, exibindo anel de foco visível (`:focus-visible`).
- **Leitores de Tela:** Formulários com tags `<label for="...">`, modais com `aria-modal="true"`, botões de ação com `aria-label` descritivos e notificações com `role="alert"` ou `aria-live="polite"`.
- **HTML Semântico:** Utilização estrita de `<header>`, `<nav>`, `<main>`, `<section>`, `<article>`, `<footer>` e botões com a tag `<button type="button|submit">`.
- **Zoom e Responsividade:** A interface deve permanecer legível e sem quebra com zoom de até 200%.

---

## 8. Guia de Identidade Visual

- **Paleta de Cores:**
  - Amarelo Ouro: `#EFB810`
  - Laranja Primário: `#EF9235`
  - Âmbar Intermediário: `#E08E3C`
  - Marrom / Café Escuro: `#7A4E21`
  - Branco Puro: `#FFFFFF`
  - Preto / Grafite: `#1A1A1A` (substituindo `#000000` estrito para maior conforto e contraste suave)
  - Cores semânticas acessíveis: Verde Receita (`#198754` / `#2E7D32`), Vermelho Despesa (`#DC3545` / `#C62828`).
- **Tipografia:** Família tipográfica **Kanit** (Google Fonts) e alternativas sans-serif modernas com alta legibilidade.

---

## 9. Ambiente de Execução e Carga Inicial de Dados (Seed das Personas)

Em consonância com a deliberação da equipe para agilidade no ciclo de desenvolvimento e avaliações acadêmicas, o sistema adota:

- **Mecanismo de Persistência Padrão:** **SQLite local** (`finaneasy.db`), sem dependência de serviços externos rodando na máquina. A arquitetura mantém total suporte a **PostgreSQL** por injeção da variável `DATABASE_URL`.
- **Carga Automática de Personas (Seed Script):**
  - **Persona 1 — Ana (Estudante e Estagiária):** E-mail `ana@finaneasy.com`, senha `senha123`. Possui histórico de movimentações da bolsa de estágio, gastos de cantina/transporte, metas para notebook e caixinha de reserva.
  - **Persona 2 — Carlos (Autônomo):** E-mail `carlos@finaneasy.com`, senha `senha123`. Possui histórico de prestação de serviços, gastos de escritório e veículos, meta de renovação de bancada e caixinha de fundo tributário.
- **Acesso Rápido na Interface:** A tela `login.html` conta com botões de 1 clique para auto-preenchimento das credenciais de Ana e Carlos, facilitando demonstrações e validações do QA.

