from datetime import datetime, timedelta, timezone

import jwt
import pytest
from django.conf import settings
from rest_framework.test import APIClient

from taskTracker.models import Task, User

pytestmark = pytest.mark.django_db

PASSWORD = "Pass1235678"


def register(email):
    data = {"email": email, "password": PASSWORD}
    return APIClient().post("/auth/register", data, format="json")


def login(email, password=PASSWORD):
    data = {"email": email, "password": password}
    return APIClient().post("/auth/login", data, format="json")


def auth_client(email):
    register(email)
    client = APIClient()
    token = login(email).data["access_token"]
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    return client


def test_register_stores_hash():
    assert register("a@example.com").status_code == 201
    user = User.objects.get(email="a@example.com")
    assert user.password != PASSWORD
    assert user.password.startswith("argon2$argon2id$")


def test_register_duplicate_email():
    register("a@example.com")
    assert register("A@example.com").status_code == 409


def test_login_token_opens_profile():
    response = auth_client("a@example.com").get("/users/me")
    assert response.status_code == 200
    assert response.data["email"] == "a@example.com"


def test_login_wrong_password():
    register("a@example.com")
    response = login("a@example.com", "WrongPass123!")
    assert response.status_code == 401
    assert "access_token" not in response.data


def test_no_token():
    assert APIClient().get("/users/me").status_code == 401
    assert APIClient().get("/tasks").status_code == 401


def test_broken_and_expired_token():
    register("a@example.com")
    user = User.objects.get(email="a@example.com")
    expired = jwt.encode(
        {"sub": str(user.id), "exp": datetime.now(timezone.utc) - timedelta(minutes=1)},
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALGORITHM,
    )
    broken = login("a@example.com").data["access_token"] + "x"

    for token in (expired, broken):
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        assert client.get("/users/me").status_code == 401


def test_own_task_crud():
    client = auth_client("a@example.com")

    created = client.post("/tasks", {"title": "Проект"}, format="json")
    assert created.status_code == 201
    url = f"/tasks/{created.data['id']}"

    assert len(client.get("/tasks").data) == 1
    assert client.get(url).status_code == 200

    updated = client.patch(url, {"status": "done"}, format="json")
    assert updated.status_code == 200
    assert updated.data["status"] == "done"

    assert client.delete(url).status_code == 204
    assert client.get(url).status_code == 404


def test_foreign_task_is_hidden():
    owner = auth_client("a@example.com")
    stranger = auth_client("b@example.com")
    task_id = owner.post("/tasks", {"title": "Секрет"}, format="json").data["id"]
    url = f"/tasks/{task_id}"

    assert stranger.get("/tasks").data == []
    assert stranger.get(url).status_code == 404
    assert stranger.patch(url, {"title": "x"}, format="json").status_code == 404
    assert stranger.delete(url).status_code == 404
    assert Task.objects.get(pk=task_id).title == "Секрет"