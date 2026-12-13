from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_index_page():
    response = client.get("/")

    assert response.status_code == 200

    assert "text/html" in (
        response.headers["content-type"]
    )

    assert "Website Monitor" in response.text


def test_index_contains_form():
    response = client.get("/")

    assert 'id="site-form"' in response.text
    assert 'id="url-input"' in response.text
    assert 'id="add-button"' in response.text


def test_index_contains_table():
    response = client.get("/")

    assert 'id="sites-table"' in response.text
    assert "<table>" in response.text


def test_stylesheet():
    response = client.get(
        "/static/style.css"
    )

    assert response.status_code == 200

    assert "text/css" in (
        response.headers["content-type"]
    )


def test_javascript():
    response = client.get(
        "/static/app.js"
    )

    assert response.status_code == 200

    assert "/api/sites" in response.text
    assert "setInterval" in response.text


def test_swagger_still_available():
    response = client.get("/docs")

    assert response.status_code == 200