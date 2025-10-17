# tests/test_api.py
import pytest
pytestmark = pytest.mark.django_db

def test_smoke_list_public(api_client, log):
    resp = api_client.get("/careers/")
    log(resp, "GET /careers/")
    assert resp.status_code == 200

def test_create_requires_auth(api_client, log):
    payload = {"title": "Hello", "content": "World"}
    resp = api_client.post("/careers/", payload, format="json")
    log(resp, "POST /careers/ (anon)")
    assert resp.status_code in (401, 403)

def test_create_success_authenticated(auth_client, log):
    client, user = auth_client
    payload = {"title": "Post X", "content": "Body X"}
    resp = client.post("/careers/", payload, format="json")
    log(resp, "POST /careers/ (auth)")
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "Post X"
    assert data["content"] == "Body X"
    assert data["username"] == user.username

def test_owner_can_patch_and_delete(auth_client, create_post, api_client, log):
    owner_client, owner = auth_client
    post = create_post(owner, title="Old", content="OldC")

    r1 = owner_client.patch(f"/careers/{post.id}/", {"title": "New"}, format="json")
    log(r1, f"PATCH /careers/{post.id}/ (owner)")
    assert r1.status_code == 200
    assert r1.json()["title"] == "New"

    r2 = owner_client.delete(f"/careers/{post.id}/")
    log(r2, f"DELETE /careers/{post.id}/ (owner)")
    assert r2.status_code == 204

    r3 = api_client.get(f"/careers/{post.id}/")
    log(r3, f"GET /careers/{post.id}/")
    assert r3.status_code == 404

def test_non_owner_cannot_modify(auth_client, create_post, create_user, api_client, log):
    owner_client, owner = auth_client
    post = create_post(owner, title="Keep", content="Keep")

    other = create_user(username="bob", password="pass123")
    api_client.login(username="bob", password="pass123")

    r1 = api_client.patch(f"/careers/{post.id}/", {"title": "Hack"}, format="json")
    log(r1, f"PATCH /careers/{post.id}/ (non-owner)")
    assert r1.status_code == 403

    r2 = api_client.delete(f"/careers/{post.id}/")
    log(r2, f"DELETE /careers/{post.id}/ (non-owner)")
    assert r2.status_code == 403

def test_comment_crud(auth_client, create_post, api_client, log):
    client, user = auth_client
    post = create_post(user, title="T", content="C")

    r1 = client.post(f"/careers/{post.id}/comments/", {"content": "Primeiro!"}, format="json")
    log(r1, f"POST /careers/{post.id}/comments/")
    assert r1.status_code in (200, 201)

    detail = client.get(f"/careers/{post.id}/")
    log(detail, f"GET /careers/{post.id}/")
    comments = detail.json().get("comments", [])
    assert comments
    comment = next((c for c in comments if c["content"] == "Primeiro!"), None)
    assert comment is not None
    cid = comment["id"]

    r2 = client.get(f"/careers/{post.id}/comments/{cid}/")
    log(r2, f"GET /careers/{post.id}/comments/{cid}/")
    assert r2.status_code == 200
    assert r2.json()["content"] == "Primeiro!"

    r3 = client.patch(f"/careers/{post.id}/comments/{cid}/", {"content": "Editado"}, format="json")
    log(r3, f"PATCH /careers/{post.id}/comments/{cid}/")
    assert r3.status_code == 200

    detail2 = client.get(f"/careers/{post.id}/")
    log(detail2, f"GET /careers/{post.id}/ (after edit)")
    edited = next((c for c in detail2.json()["comments"] if c["id"] == cid), None)
    assert edited and edited["content"] == "Editado"

    r4 = client.delete(f"/careers/{post.id}/comments/{cid}/")
    log(r4, f"DELETE /careers/{post.id}/comments/{cid}/")
    assert r4.status_code == 204

    detail3 = client.get(f"/careers/{post.id}/")
    log(detail3, f"GET /careers/{post.id}/ (after delete)")
    assert all(c["id"] != cid for c in detail3.json().get("comments", []))

def test_like_toggle_and_count(auth_client, create_post, create_user, api_client, log):
    client1, user1 = auth_client
    post = create_post(user1, title="Like", content="Test")

    r0 = client1.get(f"/careers/{post.id}/like/")
    log(r0, f"GET /careers/{post.id}/like/ (user1 initial)")
    assert r0.status_code == 200
    assert r0.json()["liked"] is False
    assert r0.json()["likes_count"] == 0

    r1 = client1.post(f"/careers/{post.id}/like/", {"liked": True}, format="json")
    log(r1, f"POST /careers/{post.id}/like/ True (user1)")
    assert r1.status_code == 200

    check1 = client1.get(f"/careers/{post.id}/like/")
    log(check1, f"GET /careers/{post.id}/like/ (user1 after like)")
    assert check1.json()["liked"] is True
    assert check1.json()["likes_count"] == 1

    user2 = create_user(username="carol", password="pass123")
    api_client.login(username="carol", password="pass123")
    r2 = api_client.post(f"/careers/{post.id}/like/", {"liked": True}, format="json")
    log(r2, f"POST /careers/{post.id}/like/ True (user2)")
    assert r2.status_code == 200

    check2 = client1.get(f"/careers/{post.id}/like/")
    log(check2, f"GET /careers/{post.id}/like/ (user1 view count)")
    assert check2.json()["likes_count"] == 2

    r3 = client1.post(f"/careers/{post.id}/like/", {"liked": False}, format="json")
    log(r3, f"POST /careers/{post.id}/like/ False (user1)")
    assert r3.status_code == 200

    check3 = client1.get(f"/careers/{post.id}/like/")
    log(check3, f"GET /careers/{post.id}/like/ (user1 after unlike)")
    assert check3.json()["liked"] is False
    assert check3.json()["likes_count"] == 1
