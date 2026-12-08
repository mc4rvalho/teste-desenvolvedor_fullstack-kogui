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

O usuário BackOffice inicial é criado uma vez, na primeira inicialização do banco, com os valores de `BACKOFFICE_NAME`, `BACKOFFICE_EMAIL`, `BACKOFFICE_LOGIN` e `BACKOFFICE_PASSWORD` de `backend/.env`. O login padrão é `admin`; defina sua própria senha nesse arquivo. Alterar essas variáveis depois que a conta foi criada não troca automaticamente a senha já armazenada.

`JWT_SECRET_KEY` é a chave privada usada pela API para assinar tokens de sessão. Ela não é a senha do BackOffice. Mantenha os valores reais somente no `.env`, nunca no GitHub. Para gerar uma chave local, rode `& $pythonExe -c "import secrets; print(secrets.token_hex(32))"` e cole o resultado em `JWT_SECRET_KEY`.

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

Requer Python 3.10 ou superior. No Windows, confira se o terminal encontra o Python:

```powershell
python --version
py -0p
```

Se o Python não estiver instalado, instale uma versão estável pelo [site oficial](https://www.python.org/downloads/windows/) e habilite **Add Python to PATH** durante a instalação. Feche e reabra o terminal depois.

Se estiver instalado, mas `python` e `py` não o encontrarem, localize a instalação:

```powershell
Get-ChildItem "$env:LOCALAPPDATA\Programs\Python" -Directory
```

Neste ambiente, o Python 3.13 está em `Python313\python.exe`. Os comandos abaixo usam esse caminho; ajuste `Python313` se sua pasta mostrar outra versão.

```powershell
cd backend
$pythonExe = "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe"
& $pythonExe -m venv .venv
$venvPython = ".\.venv\Scripts\python.exe"
& $venvPython -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
& $venvPython -m uvicorn app.main:app --reload
```

No primeiro início, preencha `BACKOFFICE_PASSWORD` com uma senha sua de pelo menos 12 caracteres e substitua o valor de exemplo de `JWT_SECRET_KEY` por uma chave gerada. O `.env` é ignorado pelo Git.

Com a API em execução, a documentação interativa fica em `http://localhost:8000/docs`. O banco SQLite e suas tabelas são inicializados automaticamente na primeira inicialização.

## Executar o frontend

Em outro terminal:

```powershell
cd frontend
npm.cmd install
npm.cmd start
```

Abra `http://localhost:4200`. O frontend usa a API local em `http://localhost:8000`.

## Testes e build

```powershell
cd backend
& .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
& .\.venv\Scripts\python.exe -m pytest -q

cd ..\frontend
npm.cmd test -- --watch=false
npm.cmd run build
```

