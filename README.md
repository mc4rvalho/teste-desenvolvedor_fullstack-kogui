# Plataforma de Publicação de Livros

Aplicação full stack para publicação e descoberta de livros, desenvolvida para o teste técnico da Kogui.

**Repositório:** [github.com/mc4rvalho/teste-desenvolvedor_fullstack-kogui](https://github.com/mc4rvalho/teste-desenvolvedor_fullstack-kogui)

**Aplicação online:** [kogui-livros.vercel.app](https://kogui-livros.vercel.app/)

**Documentação da API (Swagger):** [kogui-livros-api.onrender.com/docs](https://kogui-livros-api.onrender.com/docs)

## Deploy online e limites do plano gratuito

A interface Angular está publicada na Vercel e a API FastAPI está publicada no Render. A API usa PostgreSQL em produção; o arquivo local `backend/.env` não é enviado ao GitHub. As variáveis de ambiente de produção são configuradas nos painéis dos provedores.

O serviço da API está no plano gratuito do Render. Esse plano é suficiente para uma demonstração, mas tem limitações importantes:

- **Arquivos de imagem não são persistentes.** A API salva uploads em `/app/media`, no sistema de arquivos local do contêiner. Serviços gratuitos do Render não aceitam disco persistente; arquivos enviados podem desaparecer quando o serviço reinicia, recebe um novo deploy ou fica inativo e é suspenso. O banco pode continuar contendo os livros e os caminhos das imagens, mas as imagens correspondentes podem deixar de carregar. Para persistência duradoura seria necessário usar um serviço externo de armazenamento de objetos ou um serviço pago com disco persistente.
- **A API pode demorar para responder após inatividade.** O Render suspende serviços gratuitos após 15 minutos sem tráfego. A primeira chamada seguinte pode levar cerca de um minuto enquanto a API inicia novamente.
- **O PostgreSQL gratuito tem prazo e capacidade limitados.** Bancos Free do Render expiram 30 dias após a criação, têm limite de 1 GB e não incluem backups. Após a expiração, há 14 dias para fazer upgrade antes que o banco e os dados sejam excluídos. Portanto, a hospedagem gratuita serve para avaliação e demonstração, não para garantir disponibilidade ou retenção de dados em produção.

As limitações do plano são da hospedagem, não das regras da aplicação. Para uma avaliação temporária, a API e o site continuam utilizáveis; evite contar com as imagens enviadas ou com os dados do banco como armazenamento permanente. Referências: [limitações dos serviços gratuitos do Render](https://render.com/docs/free) e [discos persistentes](https://render.com/docs/disks).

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
- **Escritor:** cadastrado pelo BackOffice; pode explorar o catálogo público como visitante e abrir livros disponíveis de outros autores, mas a área de gestão lista e permite alterar apenas os próprios livros.
- **BackOffice:** conta inicial criada no primeiro início da API; cadastra escritores e administra qualquer publicação.

A API valida os dados e o perfil em cada operação. Os arquivos enviados são aceitos nos formatos JPEG, PNG e WEBP, limitados a 5 MB cada; um livro novo precisa de pelo menos três imagens. Na edição, o escritor/BackOffice pode adicionar imagens em seleções separadas ou marcar imagens existentes para remoção, desde que o livro continue com pelo menos três no total. A API serve as imagens pela rota `/media`.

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

## Teste manual por perfil

Consulte [docs/TESTE_MANUAL.md](docs/TESTE_MANUAL.md) para o roteiro completo. O seed cria três livros e um escritor de demonstração na primeira inicialização, sem duplicar os registros em reinicializações. Credenciais são lidas do `backend/.env` e nunca ficam no repositório:

- BackOffice: usuário definido em `BACKOFFICE_LOGIN` (padrão `admin`) e senha de `BACKOFFICE_PASSWORD`.
- Escritor demonstrativo: usuário `demo_writer` e senha de `DEMO_WRITER_PASSWORD`.
- Leitor: crie pela opção **Criar conta** na interface.
- Visitante: use o catálogo sem login.

O seed fica em `backend/app/core/initial_data.py`, escrito em Python; o requisito de dados de demonstração não pede `seed.ts`. A inicialização cria as tabelas com SQLAlchemy `create_all` e inclui contas/livros demo.

## Diferenciais opcionais

- **D1 — Docker:** `backend/Dockerfile` e `compose.yaml`.
- **D2 — PostgreSQL:** Compose sobe PostgreSQL 17, API e volumes persistentes; a execução simples segue usando SQLite.
- **D3 — PDF:** [documentação técnica da API e do portal](docs/Plataforma_Publicacao_de_Livros.pdf), gerada pelo script `docs/generate_docs.py`. A estrutura reúne contexto, afirmações e evidências inspiradas pela ISO/IEC/IEEE 15026-4:2021; não declara certificação.
- **Testes e dados demo:** suíte de API, teste Angular e seed repetível.
- **Variáveis de ambiente:** segredos backend em `backend/.env` ignorado pelo Git; `.env.example` contém apenas valores ilustrativos. Configure `API_URL` no build Angular e `CORS_ORIGINS` no serviço da API para o domínio publicado.

Para gerar novamente o PDF e instalar as dependências de verificação, a partir de `backend/`:

```powershell
& .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
& .\.venv\Scripts\python.exe ..\docs\generate_docs.py
```

### Executar API + PostgreSQL em Docker

Configure as variáveis reais em `backend/.env` (incluindo `POSTGRES_PASSWORD`, `JWT_SECRET_KEY`, `BACKOFFICE_PASSWORD` e `DEMO_WRITER_PASSWORD`), depois rode na raiz do repositório:

```powershell
docker compose --env-file backend/.env up --build -d
docker compose --env-file backend/.env ps
```

A API fica em `http://localhost:8000` e o Swagger em `/docs`. Para parar os contêineres preservando volumes e dados, rode `docker compose --env-file backend/.env down` (não acrescente `-v`). Para apenas suspender, use `docker compose --env-file backend/.env stop`; para retomar, `docker compose --env-file backend/.env start`.

O Docker Desktop e o backend WSL 2 precisam estar iniciados no Windows. Se aparecer erro `Wsl/ E_ACCESSDENIED` ou “failed to connect to the Docker API”, abra o Docker Desktop e confirme em **Settings → General** que **Use the WSL 2 based engine** está habilitado; depois rode `wsl --update` e reinicie o Docker Desktop. Nesta máquina, a API e o PostgreSQL foram iniciados com Compose; a API respondeu no health check e os livros do seed foram consultados pelos perfis Escritor e BackOffice. O PostgreSQL mantém dados no volume `postgres_data`; `down` preserva esse volume.

O estado de conformidade ponto a ponto com o PDF está em [docs/CONFORMIDADE.md](docs/CONFORMIDADE.md).

