# tests/test_permissions_extra.py
import pytest
pytestmark = pytest.mark.django_db

def test_post_owner_can_edit_others_comment(auth_client, create_user, create_post, api_client, log):
    owner_client, owner = auth_client
    post = create_post(owner, title="T", content="C")

    api_client.login(username=create_user(username="bob", password="pass123").username, password="pass123")
    r = api_client.post(f"/careers/{post.id}/comments/", {"content": "bob c1"}, format="json")
    log(r, f"POST /careers/{post.id}/comments/ by bob")
    assert r.status_code in (200, 201)

    detail = owner_client.get(f"/careers/{post.id}/")
    cid = next(c["id"] for c in detail.json()["comments"] if c["content"] == "bob c1")

    patch = owner_client.patch(f"/careers/{post.id}/comments/{cid}/", {"content": "edited by owner"}, format="json")
    log(patch, f"PATCH /careers/{post.id}/comments/{cid}/ by post owner")
    assert patch.status_code == 200

def test_non_author_and_non_owner_cannot_edit_comment(auth_client, create_user, create_post, api_client, log):
    client, alice = auth_client
    post = create_post(alice)

    r = client.post(f"/careers/{post.id}/comments/", {"content": "alice c1"}, format="json")
    log(r, f"POST /careers/{post.id}/comments/ by alice")
    assert r.status_code in (200, 201)
    cid = next(c["id"] for c in client.get(f"/careers/{post.id}/").json()["comments"] if c["content"] == "alice c1")

    api_client.login(username=create_user(username="carol", password="pass123").username, password="pass123")
    forbidden = api_client.patch(f"/careers/{post.id}/comments/{cid}/", {"content": "hacked"}, format="json")
    log(forbidden, f"PATCH /careers/{post.id}/comments/{cid}/ by carol (should 403)")
    assert forbidden.status_code == 403
