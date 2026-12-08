# Plataforma de Publicação de Livros

Aplicação full stack para publicação e descoberta de livros, desenvolvida para o teste técnico da Kogui.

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

1. Criar a aplicação FastAPI e documentar como executá-la.
2. Configurar SQLite, modelos de dados e usuário BackOffice inicial.
3. Implementar cadastro, login, autenticação e autorização por perfil.
4. Implementar catálogo, imagens, favoritos e operações de escritor/BackOffice.
5. Criar a aplicação Angular e integrar os fluxos da API.
6. Documentar decisões, credenciais de demonstração e diferenciais concluídos.

O escopo obrigatório será priorizado antes dos diferenciais opcionais (Docker, PostgreSQL e documentação PDF). A interface final também incluirá a capivara desejando boa sorte, conforme o enunciado.

O usuário BackOffice inicial é criado na primeira inicialização usando `BACKOFFICE_NAME`, `BACKOFFICE_EMAIL`, `BACKOFFICE_LOGIN` e `BACKOFFICE_PASSWORD` do arquivo `backend/.env`. Troque a senha e a chave JWT antes de publicar uma instância acessível pela internet.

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

