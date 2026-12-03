from fastapi import status

from app.database.initial_state import PLANS


def test_get_plans(client, seeded_plans):
    resp = client.get("/plans")
    assert resp.status_code == status.HTTP_200_OK

    body = resp.json()
    assert isinstance(body, list)
    assert len(body) == len(PLANS)
    for plan in body:
        assert "id" in plan
        assert "name" in plan
        assert "duration_days" in plan
        assert "price" in plan
