import pytest

from app.core.database import normalize_database_url


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        (
            "postgres://kogui:secret@db.example.com/kogui",
            "postgresql+psycopg://kogui:secret@db.example.com/kogui",
        ),
        (
            "postgresql://kogui:secret@db.example.com/kogui",
            "postgresql+psycopg://kogui:secret@db.example.com/kogui",
        ),
        ("postgresql+psycopg://kogui@db.example.com/kogui", "postgresql+psycopg://kogui@db.example.com/kogui"),
        ("sqlite:///./app.db", "sqlite:///./app.db"),
    ],
)
def test_normalize_database_url_for_psycopg3(source, expected):
    assert normalize_database_url(source) == expected
