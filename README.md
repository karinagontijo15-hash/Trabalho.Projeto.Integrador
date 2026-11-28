# FinanEasy — Sistema de Gestão Financeira Pessoal

> **"Seu dinheiro sob controle, sua vida mais tranquila."**  
> Projeto Integrado da disciplina de **Programação Web** — **Centro Universitário UNICEPLAC** (4º Semestre ADS - Turma 4ºA Noturno).

---

## 👥 Equipe do Projeto

| Integrante | Função Principal |
| :--- | :--- |
| **Gabriel Gustavo** | Líder & Banco de Dados |
| **Maria Júlia Tomáz** | Dev Back-end (FastAPI & Regras de Negócio) |
| **Samuel José** | Dev Back-end (Autenticação JWT & Endpoints) |
| **Oséias Rodrigues** | Dev Front-end (HTML5 / CSS3 / JavaScript / Bootstrap) |
| **Karina Vitória** | Design & UX (Identidade Visual, Paleta e Protótipos) |
| **João Victor Morais** | Acessibilidade (WCAG 2.1 AA & HTML Semântico) |
| **Bhruno Miranda** | Testes e Validação do Sistema (QA) |

---

## 🛠️ Tecnologias e Arquitetura

- **Front-end:** HTML5 semântico, CSS3 customizado, Bootstrap 5.3, JavaScript Vanilla assíncrono (Fetch API com `credentials: 'include'`).
- **Back-end:** Python, FastAPI, Pydantic v2.
- **Segurança & Sessão:** Autenticação JWT com Cookie **HttpOnly / SameSite: Lax** (Opção B - máxima segurança contra XSS).
- **Banco de Dados:** SQLAlchemy 2.0 (Flexível: SQLite em desenvolvimento e PostgreSQL para homologação/produção).
- **Acessibilidade:** Padrões WCAG 2.1 (contraste 4.5:1, navegação por teclado, rótulos ARIA, foco visível).

---

## 📁 Estrutura do Projeto

```text
finaneasy/
├── backend/
│   ├── app/
│   │   ├── api/             # Endpoints (auth, transações, metas, caixinhas, categorias)
│   │   ├── core/            # Configurações, banco e segurança (hash/JWT)
│   │   ├── models/          # Modelos relacionais SQLAlchemy
│   │   ├── schemas/         # Schemas de validação Pydantic
│   │   └── main.py          # Ponto de entrada FastAPI e roteamento de estáticos
│   ├── tests/
│   │   └── test_api.py      # Testes automatizados cobrindo RN01 a RN05 e CRUDs
│   └── requirements.txt
├── frontend/
│   ├── css/
│   │   └── styles.css       # Design System, variáveis de cores e WCAG
│   ├── js/
│   │   └── app.js           # Lógica cliente, integração de API e eventos
│   ├── index.html           # Landing page explicativa e ODS
│   ├── login.html           # Tela acessível de autenticação e registro
│   └── dashboard.html       # Painel principal consolidado
└── docs/
    └── SSD.md               # Documento de Especificação de Software (SSD/SDD)
```

---

## 🚀 Como Executar o Projeto Localmente

### 1. Pré-requisitos
- Python 3.10+ instalado
- (Opcional) PostgreSQL ou Docker caso queira utilizar banco PostgreSQL

### 2. Instalação das dependências
No diretório `backend`:
```bash
cd backend
python -m venv venv
# No Windows PowerShell:
.\venv\Scripts\Activate.ps1
# No Linux/Mac:
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Rodando o Servidor de Desenvolvimento
```bash
uvicorn app.main:app --reload --port 8000
```
- **Aplicação Web:** Acesse [http://localhost:8000](http://localhost:8000) no seu navegador.
- **Documentação Interativa da API (Swagger):** Acesse [http://localhost:8000/docs](http://localhost:8000/docs).
- **Redoc:** Acesse [http://localhost:8000/redoc](http://localhost:8000/redoc).

### 4. Credenciais de Demonstração (Personas do Documento de Visão)
O banco SQLite é inicializado e populado automaticamente com os dados das personas:

| Persona | E-mail | Senha Padrão | Perfil / Dados inclusos |
| :--- | :--- | :--- | :--- |
| **Ana** | `ana@finaneasy.com` | `senha123` | Estudante e estagiária, bolsa de estágio, gastos de faculdade/transporte, metas e caixinhas |
| **Carlos** | `carlos@finaneasy.com` | `senha123` | Autônomo, consultorias e projetos, despesas de escritório/veículo, caixinha de tributos |

*(Na tela de login há botões de 1 clique para auto-preenchimento das credenciais).*

### 4. Execução dos Testes Automatizados (Para Bhruno Miranda)
```bash
cd backend
pytest tests/ -v
```

### 5. Configurando PostgreSQL (Para Gabriel Gustavo)
Basta definir a variável de ambiente `DATABASE_URL`:
```bash
# Exemplo Windows PowerShell:
$env:DATABASE_URL="postgresql+psycopg2://usuario:senha@localhost:5432/finaneasy"
uvicorn app.main:app --reload
```
Caso a variável não seja informada, o sistema inicializa automaticamente no SQLite local `finaneasy.db`.
