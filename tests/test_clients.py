from datetime import date, timedelta

from fastapi import status


def test_create_client(client):
    resp = client.post("/clients", json={
        "name": "alex",
        "phone": "+79991231212"
    })
    assert resp.status_code == status.HTTP_201_CREATED
    data = resp.json()
    assert data["name"] == "alex"
    assert data["phone"] == "+79991231212"


def test_create_client_duplicate_phone(client, created_client):
    resp = client.post("/clients", json={
        "name": "real alex",
        "phone": created_client["phone"],
    })
    assert resp.status_code == status.HTTP_409_CONFLICT


def test_get_client_by_id(client, created_client):
    resp = client.get(f"/clients/{created_client['id']}")
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["name"] == "Alex"
    assert data["phone"] == "+79991231212"


def test_get_client_by_phone(client, created_client):
    resp = client.get("/clients", params={"phone": created_client["phone"]})
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["name"] == "Alex"
    assert data["phone"] == "+79991231212"


def test_add_plan_to_client(client, created_client, seeded_plans):
    plan = seeded_plans["8 занятий"]
    resp = client.post(
        f"/clients/{created_client['id']}/memberships",
        json={"plan_id": plan.id},
    )
    assert resp.status_code == status.HTTP_201_CREATED
    data = resp.json()
    assert data["plan"]['id'] == plan.id
    assert data["visits_left"] == plan.visits_count
    assert data["date_start"] == date.today().isoformat()
    assert data["date_end"] == (date.today() + timedelta(days=plan.duration_days)).isoformat()


def test_add_plan_twice_conflict(client, created_client, seeded_plans):
    plan = seeded_plans["Разовое"]
    endpoint = f"/clients/{created_client['id']}/memberships"
    client.post(endpoint, json={"plan_id": plan.id})
    assert client.post(endpoint, json={"plan_id": plan.id}).status_code == status.HTTP_409_CONFLICT


def test_add_unknown_plan(client, created_client):
    resp = client.post(
        f"/clients/{created_client['id']}/memberships",
        json={"plan_id": 4},
    )
    assert resp.status_code == status.HTTP_404_NOT_FOUND


def test_create_visit_and_decrement(client, created_client, seeded_plans):
    plan = seeded_plans["8 занятий"]
    client.post(f"/clients/{created_client['id']}/memberships", json={"plan_id": plan.id})

    resp = client.post(f"/clients/{created_client['id']}/visits")
    assert resp.status_code == status.HTTP_201_CREATED
    assert resp.json() == {"Осталось занятий": plan.visits_count - 1}

    resp = client.post(f"/clients/{created_client['id']}/visits")
    assert resp.json() == {"Осталось занятий": plan.visits_count - 2}


def test_spend_all_visits(client, created_client, seeded_plans):
    plan = seeded_plans["Разовое"]
    client.post(f"/clients/{created_client['id']}/memberships", json={"plan_id": plan.id})

    resp = client.post(f"/clients/{created_client['id']}/visits")
    assert resp.status_code == status.HTTP_201_CREATED
    assert resp.json() == {"Осталось занятий": plan.visits_count - 1}

    resp = client.post(f"/clients/{created_client['id']}/visits")
    assert resp.status_code == status.HTTP_400_BAD_REQUEST


def test_unlimited_plan(client, created_client, seeded_plans):
    plan = seeded_plans["Безлимит"]
    client.post(f"/clients/{created_client['id']}/memberships", json={"plan_id": plan.id})
    resp = {}
    for _ in range(100):
        resp = client.post(f"/clients/{created_client['id']}/visits")
    assert resp.json() == {"Осталось занятий": "Безлимит"}


def test_create_visit_without_plan(client, created_client):
    assert client.post(f"/clients/{created_client['id']}/visits").status_code == status.HTTP_400_BAD_REQUEST


def test_get_visits(client, created_client, seeded_plans):
    plan = seeded_plans["8 занятий"]
    client.post(f"/clients/{created_client['id']}/memberships", json={"plan_id": plan.id})
    client.post(f"/clients/{created_client['id']}/visits")

    resp = client.get(f"/clients/{created_client['id']}/visits")
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data['Клиент'] == 'Alex'
    assert data['Даты посещений'] == [date.today().isoformat()]
