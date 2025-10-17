# tests/test_validation.py
import pytest
pytestmark = pytest.mark.django_db

def test_create_title_minlength_fails(auth_client, log):
    client, _ = auth_client
    resp = client.post("/careers/", {"title": "ab", "content": "ok"}, format="json")
    log(resp, "POST /careers/ title minlength")
    assert resp.status_code == 400

def test_create_content_empty_fails(auth_client, log):
    client, _ = auth_client
    resp = client.post("/careers/", {"title": "Valid", "content": "  "}, format="json")
    log(resp, "POST /careers/ content empty")
    assert resp.status_code == 400

def test_patch_title_minlength_fails(auth_client, create_post, log):
    client, user = auth_client
    post = create_post(user, title="Old", content="C")
    resp = client.patch(f"/careers/{post.id}/", {"title": "a"}, format="json")
    log(resp, f"PATCH /careers/{post.id}/ title minlength")
    assert resp.status_code == 400

def test_patch_content_empty_fails(auth_client, create_post, log):
    client, user = auth_client
    post = create_post(user, title="Old", content="C")
    resp = client.patch(f"/careers/{post.id}/", {"content": "   "}, format="json")
    log(resp, f"PATCH /careers/{post.id}/ content empty")
    assert resp.status_code == 400

def test_comment_empty_rejected(auth_client, create_post, log):
    client, user = auth_client
    post = create_post(user)
    resp = client.post(f"/careers/{post.id}/comments/", {"content": "  "}, format="json")
    log(resp, f"POST /careers/{post.id}/comments/ empty")
    assert resp.status_code == 400
