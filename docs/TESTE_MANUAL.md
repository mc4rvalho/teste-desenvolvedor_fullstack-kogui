# Roteiro de teste manual

## 1. Iniciar a aplicação

No terminal da API (o comando precisa ser iniciado dentro de `backend/`):

```powershell
cd backend
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Em outro terminal, dentro de `frontend/`:

```powershell
cd frontend
npm.cmd start -- --host 127.0.0.1
```

Abra `http://127.0.0.1:4200`. A API e o Swagger ficam em `http://127.0.0.1:8000` e `http://127.0.0.1:8000/docs`.

Para encerrar, pressione **Ctrl+C** no terminal de cada serviço.

## 2. Visitante (sem conta)

1. Abra Explorar sem fazer login.
2. Pesquise `mapa` com sugestão de título e `Lia` com sugestão de autora.
3. Percorra as páginas do catálogo e confirme que os três livros demo aparecem.
4. Clique no coração: a aplicação pede login, pois visitantes não podem favoritar.

## 3. Leitor (autocadastro)

1. Clique em **Criar conta** e preencha nome, e-mail, login e senha de pelo menos oito caracteres.
2. Tente cadastrar o mesmo e-mail ou login novamente; a API deve responder com conflito.
3. Entre com login ou e-mail e senha.
4. Favorite um livro, abra **Meus favoritos**, remova-o e confirme que a lista atualizou.
5. Sem login, tente abrir `/api/favorites` no Swagger; deve retornar 401. Com perfil diferente de leitor, deve retornar 403.

## 4. Escritor

Há uma conta demo gerada pelo seed. Use o login `demo_writer` e a senha definida em `DEMO_WRITER_PASSWORD` no `backend/.env`.

1. Entre e abra **Painel de gestão**; os livros demo aparecem, inclusive os indisponíveis quando você os ocultar.
2. Edite o título/descrição e disponibilidade. As imagens atuais aparecem em miniaturas; marque **Remover** nas que quer excluir e **Manter** para cancelar essa marcação.
3. Para adicionar imagens, escolha uma ou várias vezes no campo **Adicionar imagens**; as seleções são acumuladas e pré-visualizadas. Salve quando o total restante/adicionado for pelo menos três.
4. Crie um livro com nome, descrição e **três ou mais** arquivos JPEG, PNG ou WEBP (até 5 MB cada). Na criação, também pode escolher os arquivos em etapas; a tela acumula as escolhas.
5. Tente publicar com apenas duas imagens ou remover imagens deixando menos de três; a API deve rejeitar com 422.
6. Oculte um livro e confira que ele desaparece do catálogo público.

No catálogo, **Quero ler** (Leitor) e **Ver detalhes** (Visitante/Escritor/BackOffice) abrem a descrição e galeria. Apenas leitores veem as ações de favoritos; salvar/remover favorito é separado da abertura dos detalhes.

## 5. BackOffice

Use o login `BACKOFFICE_LOGIN` (padrão `admin`) e a senha definida em `BACKOFFICE_PASSWORD` no `backend/.env`.

1. Cadastre um escritor com nome, e-mail, login e senha.
2. Saia e entre com as credenciais criadas; confirme que a conta tem o perfil ESCRITOR.
3. Como BackOffice, edite um livro de qualquer escritor e altere a disponibilidade.
4. Como escritor, tente alterar o livro de outra pessoa pelo Swagger; deve retornar 403.

## 6. Testes automatizados

Na pasta `backend/`, execute `..\.venv\Scripts\python.exe -m pytest -q`. Na pasta `frontend/`, execute `npm.cmd test -- --watch=false`. O build de produção é `npm.cmd run build`.

## 7. Perfis em uma linha

| Perfil | Cadastro | Ações principais |
| --- | --- | --- |
| Visitante | Nenhum | Ver e buscar livros disponíveis. |
| Leitor | Autocadastro no portal | Favoritar, desfavoritar e consultar sua estante. |
| Escritor | BackOffice ou conta demo | Criar, editar e ocultar apenas seus livros. |
| BackOffice | Seed inicial do backend | Cadastrar escritores e editar qualquer publicação. |
