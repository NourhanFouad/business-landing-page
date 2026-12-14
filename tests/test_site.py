import pytest

from app import create_app


@pytest.fixture
def app(tmp_path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "site.sqlite"),
                       "SECRET_KEY": "test", "ADMIN_PASSWORD": "secret"})


@pytest.fixture
def client(app):
    return app.test_client()


def test_landing_shows_the_business_content(client):
    page = client.get("/").data
    assert b"Nour Bakery" in page
    assert b"Fresh sourdough" in page
    assert b"Sourdough loaves" in page


def test_contact_form_saves_a_lead(client, app):
    response = client.post("/contact", data={"name": "Sara", "phone": "0100", "message": "Do you deliver?"},
                           follow_redirects=True)
    assert b"Thank you" in response.data
    with app.app_context():
        from app import get_db
        row = get_db().execute("SELECT * FROM leads").fetchone()
    assert row["name"] == "Sara"


def test_contact_form_needs_a_name_and_message(client, app):
    client.post("/contact", data={"name": "", "message": ""}, follow_redirects=True)
    with app.app_context():
        from app import get_db
        assert get_db().execute("SELECT COUNT(*) AS n FROM leads").fetchone()["n"] == 0


def test_admin_requires_the_password(client):
    assert b"Owner login" in client.get("/admin").data
    response = client.post("/admin", data={"password": "wrong"})
    assert b"Wrong password" in response.data


def test_admin_can_edit_and_the_site_changes(client):
    client.post("/admin", data={"password": "secret"})
    client.post("/admin", data={"business_name": "Nour Coffee", "tagline": "Roasted here",
                                "services": "Espresso|Strong and short"}, follow_redirects=True)
    page = client.get("/").data
    assert b"Nour Coffee" in page
    assert b"Roasted here" in page
    assert b"Espresso" in page


def test_admin_sees_messages(client):
    client.post("/contact", data={"name": "Omar", "message": "Table for six?"})
    client.post("/admin", data={"password": "secret"})
    page = client.get("/admin").data
    assert b"Omar" in page
    assert b"Table for six?" in page


def test_health_endpoint(client):
    assert client.get("/health").get_json()["status"] == "ok"
