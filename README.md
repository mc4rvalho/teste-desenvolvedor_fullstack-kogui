# Plataforma de Publicação de Livros

Aplicação full stack para publicação e descoberta de livros, desenvolvida para o teste técnico da Kogui.

**Repositório:** [github.com/mc4rvalho/teste-desenvolvedor_fullstack-kogui](https://github.com/mc4rvalho/teste-desenvolvedor_fullstack-kogui)

## Requisitos do teste

- **Backend:** Python com FastAPI; regras de negócio, validações e autorização ficam na API.
- **Frontend:** Angular, com interface responsiva para celular, tablet e desktop.
- **Banco de dados:** SQLite, inicializado por migrations ou script.
- **Perfis:** visitante, leitor, escritor e BackOffice.
- **Segurança:** senhas com hash, autenticação por token e autorização por perfil.
- **Livros:** nome, descrição, disponibilidade e pelo menos três imagens por publicação.
- **Leitores:** catálogo público com busca por título e autor, autocomplete e favoritos.
- **Escritores:** gerenciam somente os próprios livros.
- **BackOffice:** cadastra escritores e gerencia qualquer publicação.
- **Entrega:** repositório público no GitHub, com instruções de execução e histórico de commits organizado.

## Plano de implementação

1. [x] Criar a aplicação FastAPI e documentar como executá-la.
2. [x] Configurar SQLite, modelos de dados e usuário BackOffice inicial.
3. [x] Implementar cadastro, login, autenticação e autorização por perfil.
4. [x] Implementar catálogo, imagens, favoritos e operações de escritor/BackOffice.
5. [x] Criar a aplicação Angular e integrar os fluxos da API.
6. [x] Documentar decisões, credenciais de demonstração e os diferenciais previstos.

O escopo obrigatório será priorizado antes dos diferenciais opcionais (Docker, PostgreSQL e documentação PDF). A interface final também incluirá a capivara desejando boa sorte, conforme o enunciado.

O usuário BackOffice inicial é criado na primeira inicialização usando `BACKOFFICE_NAME`, `BACKOFFICE_EMAIL`, `BACKOFFICE_LOGIN` e `BACKOFFICE_PASSWORD` do arquivo `backend/.env`. Troque a senha e a chave JWT antes de publicar uma instância acessível pela internet.

Para a execução local com o `.env.example` sem alterações, o login inicial é `admin` e a senha é `change-me-before-deploying`.

### Perfis e funcionalidades

- **Visitante:** consulta o catálogo de livros disponíveis, filtra por título ou autor e recebe sugestões de autocomplete.
- **Leitor:** cria a própria conta e pode adicionar ou remover favoritos.
- **Escritor:** cadastrado pelo BackOffice; publica e altera apenas os próprios livros.
- **BackOffice:** conta inicial criada no primeiro início da API; cadastra escritores e administra qualquer publicação.

A API valida os dados e o perfil em cada operação. Os arquivos enviados são aceitos nos formatos JPEG, PNG e WEBP, limitados a 5 MB cada; livro novo ou substituição de imagens exige pelo menos três arquivos. A API serve as imagens pela rota `/media`.

### Rotas principais

| Contexto | Rotas |
| --- | --- |
| Autenticação | `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me` |
| Catálogo público | `GET /api/books`, `GET /api/books/autocomplete`, `GET /api/books/{id}` |
| Favoritos do leitor | `GET /api/favorites`, `POST /api/favorites/{id}`, `DELETE /api/favorites/{id}` |
| Escritor | `GET/POST /api/writer/books`, `PUT /api/writer/books/{id}`, `PATCH /api/writer/books/{id}/visibility` |
| BackOffice | `GET/POST /api/backoffice/writers`, `GET /api/backoffice/books`, `PUT /api/backoffice/books/{id}` |

Os contratos completos ficam na documentação OpenAPI em `/docs` quando a API está em execução.

## Estrutura

```text
backend/   API FastAPI e persistência SQLite
frontend/  Aplicação Angular
```

## Executar a API

Requer Python 3.10 ou superior.

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

Com a API em execução, a documentação interativa fica em `http://localhost:8000/docs`. O banco SQLite e suas tabelas são inicializados automaticamente na primeira inicialização.

