# Auditoria de conformidade com o teste Kogui

Revisão do PDF fornecido, comparando cada requisito ao código atual. “Atendido” indica que há implementação correspondente; os comandos de teste abaixo registram evidência executável, não substituindo revisão funcional no navegador.

## Contexto, perfis e requisitos funcionais

| Requisito | Estado | Implementação / verificação |
| --- | --- | --- |
| Visitante: catálogo de disponíveis, busca por título/autor e autocomplete | Atendido | API pública, paginação e catálogo Angular. |
| Leitor: autocadastro, catálogo e favoritos | Atendido | Senha com hash, favoritos por usuário e tela dedicada. |
| Escritor: cadastro pelo BackOffice, lista apenas próprios (inclusive ocultos), cria/edita/oculta os seus | Atendido | Endpoints protegidos por perfil e proprietário. |
| BackOffice inicial, cadastro de escritores e edição de qualquer publicação | Atendido | Seed usa credenciais de ambiente; rotas administrativas protegidas. |
| RF01: nome, descrição, no mínimo 3 imagens, disponibilidade e autoria | Atendido | Validação no backend, upload com limite e autor vindo da sessão. |
| RF02: catálogo disponível, filtros, autocomplete e paginação | Atendido | `q`, `author`, paginação e sugestões por título/autor. |
| RF03: adicionar/remover e visualizar favoritos | Atendido | API e fluxo de interface para leitores. |
| RF04: área de escritor | Atendido | Lista inclui indisponíveis; checagem de dono no backend. |
| RF05: BackOffice | Atendido | Cadastro e listagem de escritores; acesso e edição global de livros. |

## Regras, segurança e requisitos técnicos

| Requisito | Estado | Implementação / verificação |
| --- | --- | --- |
| Regras de negócio no backend | Atendido | Pydantic, serviços/endpoints e autorização na API. |
| Autorização por perfil e propriedade | Atendido | Dependências de perfil e checagem do autor em cada mutação. |
| Hash seguro e token | Atendido | Hash Argon2 via `pwdlib`; JWT com segredo obrigatório no ambiente e expiração. |
| E-mail e login únicos | Atendido | Restrições e checagem normalizada; conflitos HTTP 409. |
| Erros HTTP adequados | Atendido | 400/401/403/404/409/413/422 conforme o caso. 409 representa duplicidade; 413 limite de upload. |
| API Python + FastAPI / OpenAPI | Atendido | OpenAPI e Swagger em `/docs`. |
| Angular responsivo | Atendido | Aplicação adaptável e build de produção. |
| SQLite e inicialização | Atendido | SQLAlchemy `create_all` no startup; script de seed. Não há histórico Alembic. |
| Back e front separados | Atendido | Diretórios `backend/` e `frontend/`. |
| Modelo UML | Atendido | Usuario, Livro, ImagemLivro e Favorito com chaves/relacionamentos correspondentes; atributos de banco PascalCase/ID+Entidade. |

## Diferenciais e entrega

| Requisito | Estado | Implementação / evidência |
| --- | --- | --- |
| D1: API Dockerizada | Implementado; execução bloqueada nesta sessão | `backend/Dockerfile` e serviço API no Compose; a configuração YAML valida. O Docker engine não iniciou porque o Windows negou acesso ao WSL. |
| D2: PostgreSQL no Docker | Implementado; execução bloqueada nesta sessão | PostgreSQL 17, healthcheck, volume de dados e API configurada pelo Compose; modo local SQLite foi executado. Sem o engine ativo, o container Postgres não pôde ser testado. |
| D3: documentação PDF conforme referência ISO | Atendido como documentação inspirada | PDF da API/portal com contexto, controles e evidências. Organização inspirada pela ISO/IEC/IEEE 15026-4:2021; não é declaração/certificação normativa. |
| Testes automatizados | Atendido | Testes pytest de API e teste de unidade Angular; comandos no README. |
| Seed para demonstração | Atendido | Seed idempotente em Python com BackOffice, escritor e catálogo de exemplo. `seed.ts` não é necessário neste backend. |
| Variáveis de ambiente | Atendido | Backend usa `.env` ignorado; `.env.example` sem segredos. `API_URL` e `CORS_ORIGINS` configuráveis para deploy. |
| Commits organizados e GitHub público | Atendido | Histórico em commits por etapa; URL do repositório no README. |
| README, instalação e execução | Atendido | Instruções locais, Docker, builds, dados de acesso e roteiro manual. |

## Critérios de avaliação

- **Aderência funcional:** implementações mapeadas acima; testes cobrem fluxos essenciais e autorização.
- **Arquitetura e organização:** camadas FastAPI e aplicação Angular separadas; modelos, schemas, API, configuração e testes em pastas próprias.
- **Qualidade e erros:** tipagem/validação, tratamento HTTP e suíte automatizada; `create_all` é adequado ao escopo inicial, embora Alembic seja recomendável para evolução.
- **Segurança:** hash de senha, JWT, segredo fora do Git, RBAC e regras de propriedade no servidor. Antes de publicar, usar segredos exclusivos e configurar origens CORS públicas.
- **Frontend:** responsivo, busca/autocomplete, estados de conta e build Angular.
- **API:** rotas REST e documentação Swagger/OpenAPI.
- **Documentação/entrega:** README, roteiro manual, auditoria, PDF e histórico de commits.
- **Diferenciais:** Docker/PostgreSQL configurados, documentação PDF gerada, seed e testes. A execução dos contêineres depende de habilitar o Docker Desktop/WSL nesta máquina.

## Orientações gerais

Prioridade dada ao fluxo funcional antes dos opcionais. Decisões/limites documentados: SQLite é modo simples; Postgres é modo contêiner; tabelas são criadas no startup sem histórico de migração; arquivos ficam em volume local e produção escalada deve usar storage compartilhado. O deployment em Render/Vercel não faz parte desta validação local.
