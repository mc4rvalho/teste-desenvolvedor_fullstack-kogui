import base64

from app.core.database import get_db
from app.core.initial_data import seed_initial_data
from app.main import app


PNG_BYTES = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
)


def login(client, identifier: str, password: str) -> str:
    response = client.post(
        "/api/auth/login", json={"identificador": identifier, "senha": password}
    )
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def register_writer(client, admin_headers: dict[str, str], login_name: str = "writer") -> dict:
    response = client.post(
        "/api/backoffice/writers",
        headers=admin_headers,
        json={
            "nome": f"Escritor {login_name}",
            "email": f"{login_name}@example.com",
            "login": login_name,
            "senha": "writer-password-123",
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def publish_book(client, writer_headers: dict[str, str], name: str = "Livro de teste") -> dict:
    files = [
        ("imagens", (f"capa-{index}.png", PNG_BYTES, "image/png"))
        for index in range(1, 4)
    ]
    response = client.post(
        "/api/writer/books",
        headers=writer_headers,
        data={"nome": name, "descricao": "Uma história para testar.", "disponivel": "true"},
        files=files,
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_reader_registration_login_and_current_user(client):
    payload = {
        "nome": "Leitora de Teste",
        "email": "reader@example.com",
        "login": "reader",
        "senha": "reader-password-123",
    }
    registered = client.post("/api/auth/register", json=payload)
    assert registered.status_code == 201
    assert registered.json()["perfil"] == "LEITOR"
    assert "senha_hash" not in registered.json()

    duplicate = client.post("/api/auth/register", json=payload)
    assert duplicate.status_code == 409
    case_variant = client.post(
        "/api/auth/register",
        json={**payload, "email": "READER@example.com", "login": "READER"},
    )
    assert case_variant.status_code == 409

    token = login(client, "reader@example.com", payload["senha"])
    current = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert current.status_code == 200
    assert current.json()["login"] == "reader"


def test_roles_books_favorites_and_private_visibility(client):
    admin_token = login(client, "admin", "admin-password-123")
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    writer = register_writer(client, admin_headers)
    writer_token = login(client, writer["login"], "writer-password-123")
    writer_headers = {"Authorization": f"Bearer {writer_token}"}
    book = publish_book(client, writer_headers)

    catalog = client.get("/api/books")
    assert catalog.status_code == 200
    assert book["id_livro"] in {item["id_livro"] for item in catalog.json()}
    assert client.get(f"/api/books/{book['id_livro']}").status_code == 200

    reader = client.post(
        "/api/auth/register",
        json={
            "nome": "Leitora",
            "email": "reader@example.com",
            "login": "reader",
            "senha": "reader-password-123",
        },
    )
    assert reader.status_code == 201
    reader_headers = {
        "Authorization": f"Bearer {login(client, 'reader', 'reader-password-123')}"
    }
    favorite = client.post(f"/api/favorites/{book['id_livro']}", headers=reader_headers)
    assert favorite.status_code == 201
    assert len(client.get("/api/favorites", headers=reader_headers).json()) == 1

    hidden = client.patch(
        f"/api/writer/books/{book['id_livro']}/visibility",
        headers=writer_headers,
        data={"disponivel": "false"},
    )
    assert hidden.status_code == 200
    assert client.get("/api/books", params={"q": book["nome"]}).json() == []
    assert client.get(f"/api/books/{book['id_livro']}").status_code == 404
    assert client.get("/api/favorites", headers=reader_headers).json() == []
    assert client.get(f"/api/books/{book['id_livro']}", headers=writer_headers).status_code == 200

    removed = client.delete(f"/api/favorites/{book['id_livro']}", headers=reader_headers)
    assert removed.status_code == 204

    admin_edit = client.put(
        f"/api/backoffice/books/{book['id_livro']}",
        headers=admin_headers,
        data={"nome": "Revisado pelo BackOffice", "disponivel": "true"},
    )
    assert admin_edit.status_code == 200
    assert admin_edit.json()["nome"] == "Revisado pelo BackOffice"


def test_writer_cannot_edit_another_writers_book_and_image_minimum_is_enforced(client):
    admin_headers = {
        "Authorization": f"Bearer {login(client, 'admin', 'admin-password-123')}"
    }
    writer_one = register_writer(client, admin_headers, "writer-one")
    writer_two = register_writer(client, admin_headers, "writer-two")
    first_headers = {
        "Authorization": f"Bearer {login(client, writer_one['login'], 'writer-password-123')}"
    }
    second_headers = {
        "Authorization": f"Bearer {login(client, writer_two['login'], 'writer-password-123')}"
    }
    book = publish_book(client, first_headers)

    denied = client.put(
        f"/api/writer/books/{book['id_livro']}",
        headers=second_headers,
        data={"nome": "Tentativa de edição"},
    )
    assert denied.status_code == 403

    too_few_images = client.post(
        "/api/writer/books",
        headers=first_headers,
        data={"nome": "Sem imagens suficientes", "descricao": "Deve falhar."},
        files=[("imagens", ("uma.png", PNG_BYTES, "image/png"))],
    )
    assert too_few_images.status_code == 422


def test_protected_routes_require_authentication(client):
    assert client.get("/api/auth/me").status_code == 401
    assert client.get("/api/favorites").status_code == 401
    assert client.get("/api/writer/books").status_code == 401
    assert client.get("/api/backoffice/books").status_code == 401


def test_catalog_search_autocomplete_and_pagination(client):
    empty_suggestions = client.get("/api/books/autocomplete", params={"q": ""})
    assert empty_suggestions.status_code == 200
    assert empty_suggestions.json() == {"titulos": [], "autores": []}

    title_suggestions = client.get("/api/books/autocomplete", params={"q": "mapa"})
    assert title_suggestions.status_code == 200
    assert "O mapa das pequenas coisas" in title_suggestions.json()["titulos"]

    author_suggestions = client.get("/api/books/autocomplete", params={"q": "lia"})
    assert "Lia Martins" in author_suggestions.json()["autores"]

    first_page = client.get("/api/books", params={"page": 1, "page_size": 1}).json()
    second_page = client.get("/api/books", params={"page": 2, "page_size": 1}).json()
    assert len(first_page) == len(second_page) == 1
    assert first_page[0]["id_livro"] != second_page[0]["id_livro"]


def test_book_images_can_be_added_individually_and_removed_safely(client):
    admin_headers = {
        "Authorization": f"Bearer {login(client, 'admin', 'admin-password-123')}"
    }
    writer = register_writer(client, admin_headers, "image-writer")
    writer_headers = {
        "Authorization": f"Bearer {login(client, writer['login'], 'writer-password-123')}"
    }
    book = publish_book(client, writer_headers, "Livro com galeria editável")

    one_image = ("imagem-extra.png", PNG_BYTES, "image/png")
    appended = client.put(
        f"/api/writer/books/{book['id_livro']}",
        headers=writer_headers,
        files=[("imagens", one_image)],
    )
    assert appended.status_code == 200, appended.text
    assert len(appended.json()["imagens"]) == 4

    removed_id = appended.json()["imagens"][0]["id_imagem_livro"]
    removed = client.put(
        f"/api/backoffice/books/{book['id_livro']}",
        headers=admin_headers,
        data={"remover_imagem_ids": str(removed_id)},
    )
    assert removed.status_code == 200, removed.text
    assert len(removed.json()["imagens"]) == 3

    would_break_minimum = client.put(
        f"/api/writer/books/{book['id_livro']}",
        headers=writer_headers,
        data={"remover_imagem_ids": str(removed.json()["imagens"][0]["id_imagem_livro"])},
    )
    assert would_break_minimum.status_code == 422
    writer_books = client.get("/api/writer/books", headers=writer_headers).json()
    persisted = next(item for item in writer_books if item["id_livro"] == book["id_livro"])
    assert len(persisted["imagens"]) == 3


def test_demo_seed_is_idempotent(client):
    db_dependency = app.dependency_overrides[get_db]()
    db = next(db_dependency)
    try:
        seed_initial_data(db)
        seed_initial_data(db)
    finally:
        try:
            next(db_dependency)
        except StopIteration:
            pass

    first = client.get("/api/books").json()
    assert len(first) == 3
    again = client.get("/api/books").json()
    assert [book["id_livro"] for book in first] == [book["id_livro"] for book in again]
