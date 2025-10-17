# tests/test_like_behavior.py
import pytest
from rest_framework.test import APIClient
pytestmark = pytest.mark.django_db

def test_like_requires_auth(api_client, create_user, create_post, log):
    user = create_user()
    post = create_post(user)
    r = api_client.post(f"/careers/{post.id}/like/", {"liked": True}, format="json")
    log(r, f"POST /careers/{post.id}/like/ (anon)")
    assert r.status_code in (401, 403)

def test_like_get_anonymous(api_client, create_user, create_post, log):
    user = create_user()
    post = create_post(user)
    r = api_client.get(f"/careers/{post.id}/like/")
    log(r, f"GET /careers/{post.id}/like/ (anon)")
    assert r.status_code in (401, 403)

def test_like_idempotent(auth_client, create_post, log):
    client, user = auth_client
    post = create_post(user)

    r1 = client.post(f"/careers/{post.id}/like/", {"liked": True}, format="json")
    log(r1, f"POST /careers/{post.id}/like/ True #1")
    assert r1.status_code == 200

    r2 = client.post(f"/careers/{post.id}/like/", {"liked": True}, format="json")
    log(r2, f"POST /careers/{post.id}/like/ True #2 (idempotent)")
    assert r2.status_code == 200

    state = client.get(f"/careers/{post.id}/like/")
    log(state, f"GET /careers/{post.id}/like/ state")
    assert state.json()["liked"] is True
    assert state.json()["likes_count"] == 1
