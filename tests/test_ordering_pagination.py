# tests/test_ordering_pagination.py
import pytest
pytestmark = pytest.mark.django_db

def test_ordering_created_datetime_desc(auth_client, create_post, log):
    client, user = auth_client
    create_post(user, title="p1")
    create_post(user, title="p2")
    create_post(user, title="p3")

    resp = client.get("/careers/?ordering=-created_datetime&limit=100")
    log(resp, "GET /careers/?ordering=-created_datetime")
    assert resp.status_code == 200
    titles = [item["title"] for item in resp.json()["results"]]
    assert titles[:3] == ["p3", "p2", "p1"]

def test_pagination_limit_offset(auth_client, create_post, log):
    client, user = auth_client
    create_post(user, title="p1")
    create_post(user, title="p2")
    create_post(user, title="p3")
    create_post(user, title="p4")
    create_post(user, title="p5")

    resp = client.get("/careers/?ordering=created_datetime&limit=2&offset=2")
    log(resp, "GET /careers/?ordering=created_datetime&limit=2&offset=2")
    assert resp.status_code == 200
    titles = [item["title"] for item in resp.json()["results"]]
    assert len(titles) == 2
    assert titles == ["p3", "p4"]
