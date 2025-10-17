# tests/test_throttling.py
import pytest
from django.core.cache import cache

pytestmark = pytest.mark.django_db

@pytest.fixture(autouse=True)
def throttle_low(settings):
    rates = settings.REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]
    rates["comments"] = "2/min"
    rates["like"] = "2/min"
    yield

@pytest.fixture(autouse=True)
def clear_throttle_cache():
    cache.clear()
    yield
    cache.clear()

def test_comments_throttled(auth_client, create_post, log):
    client, user = auth_client
    post = create_post(user)

    r1 = client.post(f"/careers/{post.id}/comments/", {"content": "c1"}, format="json")
    log(r1, f"POST /careers/{post.id}/comments/ #1")
    assert r1.status_code in (200, 201)

    r2 = client.post(f"/careers/{post.id}/comments/", {"content": "c2"}, format="json")
    log(r2, f"POST /careers/{post.id}/comments/ #2")
    assert r2.status_code in (200, 201)

    r3 = client.post(f"/careers/{post.id}/comments/", {"content": "c3"}, format="json")
    log(r3, f"POST /careers/{post.id}/comments/ #3 (should throttle)")
    assert r3.status_code == 429

def test_like_throttled(auth_client, create_post, log):
    client, user = auth_client
    post = create_post(user)

    r1 = client.post(f"/careers/{post.id}/like/", {"liked": True}, format="json")
    log(r1, f"POST /careers/{post.id}/like/ #1 True")
    assert r1.status_code == 200

    r2 = client.post(f"/careers/{post.id}/like/", {"liked": False}, format="json")
    log(r2, f"POST /careers/{post.id}/like/ #2 False")
    assert r2.status_code == 200

    r3 = client.post(f"/careers/{post.id}/like/", {"liked": True}, format="json")
    log(r3, f"POST /careers/{post.id}/like/ #3 True (should throttle)")
    assert r3.status_code == 429
