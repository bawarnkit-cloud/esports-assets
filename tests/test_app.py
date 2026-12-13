import os
import sys

import pytest

# Add the parent directory to sys.path so we can import app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# app.py refuses to start without SECRET_KEY. Use a throwaway value for tests
# so they run in CI (GitHub Actions) without a .env file.
os.environ.setdefault("SECRET_KEY", "test-secret-key-not-for-production")

from app import app  # noqa: E402
import routes.public  # noqa: E402


class FakeCursor:
    """Stands in for a psycopg2 cursor: every query returns no rows."""

    def execute(self, query, params=None):
        pass

    def fetchall(self):
        return []

    def fetchone(self):
        return None

    def close(self):
        pass


class FakeDB:
    def cursor(self):
        return FakeCursor()

    def commit(self):
        pass

    def rollback(self):
        pass

    def close(self):
        pass


@pytest.fixture
def client(monkeypatch):
    # Tests must not need a real Postgres database (CI has none).
    monkeypatch.setattr(routes.public, "get_db", lambda: FakeDB())
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


@pytest.fixture
def logged_in_client(client):
    with client.session_transaction() as sess:
        sess["user"] = "testuser"
        sess["user_avatar"] = False
    return client


def test_login_page_loads(client):
    """The login page is public and returns 200."""
    response = client.get('/login')
    assert response.status_code == 200


def test_homepage_redirects_when_logged_out(client):
    """Visitors who are not logged in are sent to /login."""
    response = client.get('/')
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


def test_teams_page_redirects_when_logged_out(client):
    response = client.get('/teams')
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


def test_homepage_loads(logged_in_client):
    """Test that the homepage returns a 200 status code for a logged-in user."""
    response = logged_in_client.get('/')
    assert response.status_code == 200


def test_teams_page_loads(logged_in_client):
    """Test that the teams page loads properly for a logged-in user."""
    response = logged_in_client.get('/teams')
    assert response.status_code == 200
