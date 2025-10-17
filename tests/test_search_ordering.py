# tests/test_search_ordering.py
import pytest
pytestmark = pytest.mark.django_db

def test_search_by_title(auth_client, create_post, api_client, create_user, log):
    client, user = auth_client
    create_post(user, title="Learn Django", content="a")
    create_post(user, title="Learn React", content="b")
    create_post(user, title="Something else", content="c")

    r = api_client.get("/careers/?search=Learn&limit=100")
    log(r, "GET /careers/?search=Learn&limit=100")
    assert r.status_code == 200
    titles = [x["title"] for x in r.json()["results"]]
    assert "Learn Django" in titles and "Learn React" in titles

def test_ordering_by_likes_count_desc(auth_client, create_user, create_post, api_client, log):
    client1, u1 = auth_client
    u2 = create_user(username="bob", password="pass123")
    u3 = create_user(username="carol", password="pass123")

    p1 = create_post(u1, title="p1")
    p2 = create_post(u1, title="p2")
    p3 = create_post(u1, title="p3")

    api_client.login(username="bob", password="pass123")
    api_client.post(f"/careers/{p3.id}/like/", {"liked": True}, format="json")

    api_client.login(username="carol", password="pass123")
    api_client.post(f"/careers/{p3.id}/like/", {"liked": True}, format="json")
    api_client.post(f"/careers/{p2.id}/like/", {"liked": True}, format="json")

    r = client1.get("/careers/?ordering=-likes_count&limit=100")
    log(r, "GET /careers/?ordering=-likes_count&limit=100")
    assert r.status_code == 200
    titles = [x["title"] for x in r.json()["results"]]
    assert titles.index("p3") < titles.index("p2") < titles.index("p1")
