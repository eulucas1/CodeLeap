# tests/test_comment_idempotency.py
import pytest
pytestmark = pytest.mark.django_db

def test_comment_same_content_quickly_is_not_duplicated(auth_client, create_post, log):
    client, user = auth_client
    post = create_post(user)

    r1 = client.post(f"/careers/{post.id}/comments/", {"content": "dup"}, format="json")
    log(r1, f"POST /careers/{post.id}/comments/ dup #1")
    assert r1.status_code in (200, 201)

    r2 = client.post(f"/careers/{post.id}/comments/", {"content": "dup"}, format="json")
    log(r2, f"POST /careers/{post.id}/comments/ dup #2 (should not duplicate)")
    assert r2.status_code in (200, 201)

    detail = client.get(f"/careers/{post.id}/")
    log(detail, f"GET /careers/{post.id}/ after dup")
    comments = [c for c in detail.json().get("comments", []) if c["content"] == "dup"]
    assert len(comments) == 1
