# tests/test_smoke.py
import pytest
pytestmark = pytest.mark.django_db

def test_list_public_ok(db, api_client, log):
    resp = api_client.get("/careers/")
    log(resp, "GET /careers/")
    assert resp.status_code == 200
    body = resp.json()
    assert {"count", "next", "previous", "results"} <= set(body.keys())
