def test_root_serves_index_html(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Kalori Takip" in response.text


def test_static_assets_are_served(client):
    assert client.get("/static/style.css").status_code == 200
    assert client.get("/static/app.js").status_code == 200


def test_missing_static_file_returns_404(client):
    assert client.get("/static/olmayan-dosya.css").status_code == 404
