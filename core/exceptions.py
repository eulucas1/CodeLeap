# core/exceptions.py
from typing import Any, Dict
from rest_framework.views import exception_handler as drf_exception_handler
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import (
    ValidationError,
    NotAuthenticated,
    AuthenticationFailed,
    PermissionDenied,
    NotFound,
    MethodNotAllowed,
    ParseError,
    UnsupportedMediaType,
    Throttled,
)
from django.utils.translation import gettext as _


def _as_plain_errors(data: Any) -> Dict[str, Any]:
    """
    Mantém a estrutura original do DRF (dict com chaves de campos) quando for apropriado.
    Se vier lista/str, converte para dict sob 'non_field_errors'.
    """
    if isinstance(data, dict):
        return data
    if isinstance(data, list):
        return {"non_field_errors": data}
    return {"non_field_errors": [str(data)]}


def api_exception_handler(exc, context):
    """
    Padroniza payload de erros SEM quebrar compatibilidade com os testes existentes.
    - adiciona 'code' e 'detail'
    - mantém chaves de campo na raiz (ex.: 'title'), como o DRF já faz
    """
    response: Response | None = drf_exception_handler(exc, context)
    if response is None:
        return None

    status_code = response.status_code
    data = response.data
    new_payload: Dict[str, Any] = {}

    # Mapeia mensagens/códigos
    if isinstance(exc, ValidationError):
        errors = _as_plain_errors(data)
        new_payload = {
            "code": "validation_error",
            "detail": _("Dados inválidos."),
            "errors": errors,
            **errors,  # mantém campos na raiz por compatibilidade com testes
        }
        response.status_code = status.HTTP_400_BAD_REQUEST

    elif isinstance(exc, (NotAuthenticated, AuthenticationFailed)):
        new_payload = {
            "code": "not_authenticated",
            "detail": _("Autenticação necessária."),
        }
        response.status_code = status.HTTP_401_UNAUTHORIZED

    elif isinstance(exc, PermissionDenied):
        new_payload = {
            "code": "permission_denied",
            "detail": _("Você não tem permissão para esta ação."),
        }
        response.status_code = status.HTTP_403_FORBIDDEN

    elif isinstance(exc, NotFound):
        new_payload = {
            "code": "not_found",
            "detail": _("Recurso não encontrado."),
        }
        response.status_code = status.HTTP_404_NOT_FOUND

    elif isinstance(exc, MethodNotAllowed):
        new_payload = {
            "code": "method_not_allowed",
            "detail": _("Método não permitido."),
        }
        response.status_code = status.HTTP_405_METHOD_NOT_ALLOWED

    elif isinstance(exc, ParseError):
        new_payload = {
            "code": "parse_error",
            "detail": _("Erro ao interpretar a requisição."),
        }
        response.status_code = status.HTTP_400_BAD_REQUEST

    elif isinstance(exc, UnsupportedMediaType):
        new_payload = {
            "code": "unsupported_media_type",
            "detail": _("Tipo de mídia não suportado."),
            "media_type": getattr(exc, "media_type", None),
        }
        response.status_code = status.HTTP_415_UNSUPPORTED_MEDIA_TYPE

    elif isinstance(exc, Throttled):
        new_payload = {
            "code": "throttled",
            "detail": _("Muitas requisições. Tente novamente mais tarde."),
            "retry_after": getattr(exc, "wait", None),
        }
        # DRF já adiciona Retry-After no header; mantemos o body claro também.
        response.status_code = status.HTTP_429_TOO_MANY_REQUESTS

    else:
        # fallback: inclui code genérico sem remover dados originais
        new_payload = {
            "code": "error",
            "detail": _("Ocorreu um erro."),
            "errors": _as_plain_errors(data),
            **_as_plain_errors(data),
        }

    response.data = new_payload
    return response
