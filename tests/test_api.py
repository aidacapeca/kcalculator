import uuid

import pytest
from alembic import command
from sqlalchemy import text

from db import engine
from seed import seed
from security import password_hasher

USER = {"name": "Ana", "username": "ana", "password": "secret-password"}
FOOD = {"name": "Quinoa", "calories_per_unit": 368, "proteins_per_unit": 14.1, "serving_unit": "g"}


def test_models_match_migrations(alembic_config):
    command.check(alembic_config)


def test_seed_loads_foods_once(client):
    assert seed() == 66
    assert seed() == 0
    foods = client.get("/all-foods").json()
    assert len(foods) == 66
    detail = client.get(f"/food/{foods[0]['id']}")
    assert detail.status_code == 200
    assert detail.json() == foods[0]


def test_food_not_found_and_invalid_id(client):
    assert client.get(f"/food/{uuid.uuid4()}").status_code == 404
    assert client.get("/food/1").status_code == 422


def test_admin_can_add_foods(client, admin):
    assert client.post("/food", json=FOOD, headers=admin).status_code == 200
    assert len(client.post("/bulk-upload-foods", json=[FOOD, FOOD], headers=admin).json()) == 2
    assert client.post("/bulk-upload-foods", json=[], headers=admin).status_code == 400


def test_admin_can_update_foods(client, admin):
    food_id = client.post("/food", json=FOOD, headers=admin).json()["id"]
    updated = client.put(f"/food/{food_id}", json={"calories_per_unit": 370}, headers=admin).json()
    assert (updated["calories_per_unit"], updated["name"]) == (370, "Quinoa")
    bulk = client.put("/bulk-update-foods", json=[{"id": food_id, "name": "Quinoa cruda"}], headers=admin)
    assert bulk.json()[0]["name"] == "Quinoa cruda"
    assert client.put(f"/food/{food_id}", json={}, headers=admin).status_code == 400
    assert client.put(f"/food/{uuid.uuid4()}", json={"name": "x"}, headers=admin).status_code == 404
    missing = [{"id": str(uuid.uuid4()), "name": "x"}]
    assert client.put("/bulk-update-foods", json=missing, headers=admin).status_code == 404


def test_creates_several_users_without_exposing_passwords(client, admin):
    first = client.post("/user", json=USER)
    second = client.post("/user", json={**USER, "username": "eva", "sex": "F"})
    assert first.status_code == second.status_code == 200
    assert "password" not in first.text
    with engine.connect() as connection:
        stored = connection.execute(text("SELECT password_hash FROM users WHERE username = 'ana'")).scalar_one()
    assert password_hasher.verify(stored, USER["password"])
    assert len(client.get("/all-users", headers=admin).json()) == 2
    assert client.get(f"/user/{first.json()['id']}", headers=admin).json() == first.json()


def test_repeated_username_and_short_password(client):
    client.post("/user", json=USER)
    assert client.post("/user", json=USER).status_code == 409
    assert client.post("/user", json={**USER, "username": "eva", "password": "short"}).status_code == 422


@pytest.mark.parametrize("headers", [{}, {"X-Admin-Key": "wrong"}])
def test_admin_routes_need_the_key(client, headers):
    assert client.get("/all-users", headers=headers).status_code == 401
    assert client.get(f"/user/{uuid.uuid4()}", headers=headers).status_code == 401
    assert client.post("/food", json=FOOD, headers=headers).status_code == 401
    assert client.post("/bulk-upload-foods", json=[FOOD], headers=headers).status_code == 401
    assert client.put(f"/food/{uuid.uuid4()}", json=FOOD, headers=headers).status_code == 401
    assert client.put("/bulk-update-foods", json=[], headers=headers).status_code == 401


def test_admin_routes_are_closed_without_a_configured_key(client, monkeypatch):
    monkeypatch.delenv("ADMIN_API_KEY")
    assert client.get("/all-users", headers={"X-Admin-Key": ""}).status_code == 401


def test_migration_hashes_existing_passwords(alembic_config):
    command.downgrade(alembic_config, "0001")
    with engine.begin() as connection:
        connection.execute(
            text("INSERT INTO users (id, name, username, password) VALUES (:id, 'Ana', 'ana', 'plain')"),
            {"id": uuid.uuid4()},
        )
    command.upgrade(alembic_config, "head")
    with engine.connect() as connection:
        stored = connection.execute(text("SELECT password_hash FROM users")).scalar_one()
    assert password_hasher.verify(stored, "plain")
