import json
import logging
import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from posts.models import Post

logger = logging.getLogger("tests")
logger.setLevel(logging.INFO)

@pytest.fixture(autouse=True)
def _log_test_header(request):
    logger.info("=== START %s ===", request.node.name)
    yield
    logger.info("=== END %s ===", request.node.name)

@pytest.fixture
def log():
    """
    log(resp, label="GET /path"): loga status + preview do body
    """
    def _log_response(resp, label=""):
        # status
        logger.info("RESP %s -> status=%s", label, getattr(resp, "status_code", "?"))
        # body (JSON se possível)
        try:
            body = resp.json()
            preview = json.dumps(body, ensure_ascii=False)[:800]
        except Exception:
            try:
                preview = (resp.content or b"")[:800].decode("utf-8", "ignore")
            except Exception:
                preview = str(resp)[:800]
        logger.info("BODY %s", preview)
        return resp
    return _log_response

@pytest.fixture
def api_client():
    c = APIClient()
    # força JSON para evitar HTML do Browsable API nos testes padrão
    c.defaults["HTTP_ACCEPT"] = "application/json"
    return c

@pytest.fixture
def create_user(db):
    def _create(username="alice", password="pass123"):
        return User.objects.create_user(username=username, password=password)
    return _create

@pytest.fixture
def auth_client(db, api_client, create_user):
    """Retorna (client_autenticado, user)."""
    user = create_user()
    api_client.login(username=user.username, password="pass123")
    return api_client, user

@pytest.fixture
def create_post(db):
    def _create(owner, title="T1", content="C1"):
        return Post.objects.create(
            owner=owner,
            username=owner.username,
            title=title,
            content=content,
        )
    return _create
