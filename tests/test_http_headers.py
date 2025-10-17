# tests/test_http_headers.py
import pytest
pytestmark = pytest.mark.django_db

def test_cache_headers_on_list_and_detail(auth_client, create_post, api_client, log):
    client, user = auth_client
    post = create_post(user)

    r_list = api_client.get("/careers/")
    log(r_list, "GET /careers/ headers")
    assert r_list.status_code == 200
    assert r_list.headers.get("Cache-Control") == "no-store"
    assert "Last-Modified" in r_list.headers

    r_detail = api_client.get(f"/careers/{post.id}/")
    log(r_detail, f"GET /careers/{post.id}/ headers")
    assert r_detail.status_code == 200
    assert r_detail.headers.get("Cache-Control") == "no-store"
    assert "Last-Modified" in r_detail.headers
