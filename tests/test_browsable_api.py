# tests/test_browsable_api.py
import pytest
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db

def test_browsable_create_redirects_list(auth_client, log):
    client, user = auth_client
    html = APIClient()
    html.defaults["HTTP_ACCEPT"] = "text/html"
    assert html.login(username=user.username, password="pass123") is True

    r = html.post("/careers/", {"title": "via html", "content": "ok"})
    log(r, "POST /careers/ (html)")
    assert r.status_code == 303
    assert "Location" in r.headers
    assert r.headers["Location"].endswith("/careers/")

def test_browsable_like_redirects_detail(auth_client, create_post, log):
    client, user = auth_client
    post = create_post(user)
    html = APIClient()
    html.defaults["HTTP_ACCEPT"] = "text/html"
    html.login(username=user.username, password="pass123")

    r = html.post(f"/careers/{post.id}/like/", {"liked": "true"})
    log(r, f"POST /careers/{post.id}/like/ (html)")
    assert r.status_code == 303
    assert r.headers["Location"].endswith(f"/careers/{post.id}/")
