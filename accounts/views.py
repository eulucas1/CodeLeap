# accounts/views.py
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiResponse

from .serializers import RegisterSerializer, LoginSerializer

@extend_schema(
    methods=["POST"],
    request=RegisterSerializer,
    responses={
        201: OpenApiResponse(description="Usuário criado"),
        400: OpenApiResponse(description="username and password required ou username já existe"),
    },
)
@api_view(["POST"])
@permission_classes([AllowAny])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    username = serializer.validated_data["username"]
    password = serializer.validated_data["password"]

    if User.objects.filter(username=username).exists():
        return Response({"detail": "Username already exists."}, status=400)

    user = User.objects.create_user(username=username, password=password)
    return Response({"username": user.username}, status=201)


@extend_schema(
    methods=["POST"],
    request=LoginSerializer,
    responses={
        200: OpenApiResponse(description="Login OK"),
        400: OpenApiResponse(description="Invalid credentials / required fields"),
    },
)
@api_view(["POST"])
@permission_classes([AllowAny])
def login_view(request):
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    user = authenticate(
        username=serializer.validated_data["username"],
        password=serializer.validated_data["password"],
    )
    if not user:
        return Response({"detail": "Invalid credentials"}, status=400)

    login(request, user)
    return Response({"username": user.username}, status=200)


@extend_schema(
    methods=["POST"],
    request=None,
    responses={200: OpenApiResponse(description="Logout OK")},
)
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout_view(request):
    logout(request)
    return Response({"detail": "Logged out"}, status=200)
