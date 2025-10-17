from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from posts.views import PostViewSet
from accounts.views import register, login_view, logout_view
from codeleap_backend.health import healthz

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

router = DefaultRouter()
router.register(r"careers", PostViewSet, basename="careers")

urlpatterns = [
    path('healthz/', healthz, name='healthz'),
    path("admin/", admin.site.urls),
    path("", include(router.urls)),

    # DRF login/logout padrão (usado pelo /api-auth/login/)
    path("api-auth/", include("rest_framework.urls")),

    # suas rotas de auth
    path("auth/register/", register, name="register"),
    path("auth/login/", login_view, name="login"),
    path("auth/logout/", logout_view, name="logout"),

    # 👇 alias para o link do template de login (resolve o NoReverseMatch)
    path("register/", register, name="register-ui"),

    # Swagger
    path("schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
]
