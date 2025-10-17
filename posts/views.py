# posts/views.py
from datetime import timedelta

from django.db import transaction, IntegrityError
from django.db.models import Max, Count, Prefetch
from django.utils import timezone
from django.utils.http import http_date

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.reverse import reverse
from rest_framework.renderers import BrowsableAPIRenderer

from .models import Post, Comment, Like
from .serializers import (
    PostSerializer,
    PostCreateSerializer,
    PostUpdateSerializer,
    CommentCreateSerializer,
    CommentUpdateSerializer,
    LikeToggleSerializer,
)
from .permissions import (
    IsAuthenticatedOrReadOnly,
    IsPostOwner,
    IsCommentAuthorOrPostOwnerForUnsafe,
)
from .pagination import DefaultLimitOffsetPagination


def _is_browsable(request) -> bool:
    return isinstance(getattr(request, "accepted_renderer", None), BrowsableAPIRenderer)


class PostViewSet(viewsets.ModelViewSet):
    """ViewSet para /careers/"""

    # ❌ desabilita PUT (mantém PATCH)
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    # busca base (sem ordering fixo aqui; veremos em filter_queryset)
    queryset = (
        Post.objects.all()
        .select_related("owner")
        .prefetch_related(Prefetch('comments', queryset=Comment.objects.order_by('seq','created_datetime','pk')))
        .annotate(likes_count=Count("likes"))
    )

    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["username", "title", "content"]
    ordering_fields = ["created_datetime", "id", "title", "username", "likes_count"]
    pagination_class = DefaultLimitOffsetPagination

    # --- throttling por ação (antes de get_throttles rodar) ---
    throttle_scope_map = {
        "comments": "comments",
        "comment_detail": "comments",
        "like": "like",
    }

    def get_throttles(self):
        # define o escopo com base na action antes de instanciar throttles
        self.throttle_scope = self.throttle_scope_map.get(self.action)
        return super().get_throttles()

    def get_view_description(self, html=False):
        # remove o texto de ajuda no topo do Browsable API
        return ""

    # ---- Permissões ----
    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.AllowAny()]
        if self.action == "create":
            # POST: autenticado
            return [IsAuthenticatedOrReadOnly()]
        if self.action in ("update", "partial_update", "destroy"):
            return [permissions.IsAuthenticated(), IsPostOwner()]
        if self.action in ("like", "comments", "comment_detail"):
            return [permissions.IsAuthenticated()]
        return super().get_permissions()

    # ---- Serializer por ação ----
    def get_serializer_class(self):
        if self.action == "create":
            return PostCreateSerializer
        if self.action in ("update", "partial_update"):
            return PostUpdateSerializer
        if self.action == "like":
            return LikeToggleSerializer
        if self.action == "comments" and getattr(self.request, "method", "").upper() == "POST":
            return CommentCreateSerializer
        if self.action == "comment_detail" and getattr(self.request, "method", "").upper() == "PATCH":
            return CommentUpdateSerializer
        return PostSerializer

    # ✅ contexto extra para checkbox do like no Browsable API
    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        if self.action == "like" and self.request.user.is_authenticated:
            try:
                post = self.get_object()
                ctx["like_initial"] = post.likes.filter(user=self.request.user).exists()
            except Exception:
                ctx["like_initial"] = False
        return ctx

    # ---- Ordenação: desempate por PK para created_datetime ----
    def filter_queryset(self, queryset):
        qs = super().filter_queryset(queryset)
        ordering = self.request.query_params.get("ordering")
        if ordering == "-created_datetime":
            return qs.order_by("-created_datetime", "-pk")
        if ordering == "created_datetime":
            return qs.order_by("created_datetime", "pk")
        # sem ordering explícito, padrão: mais recente primeiro (com desempate)
        if not ordering:
            return qs.order_by("-created_datetime", "-pk")
        return qs

    # ---- criação de post ----
    def perform_create(self, serializer):
        user = self.request.user
        serializer.save(owner=user, username=user.username)

    # 🔁 PRG no Browsable API e, em JSON, retornar o Post completo
    def create(self, request, *args, **kwargs):
        create_serializer = self.get_serializer(data=request.data)
        create_serializer.is_valid(raise_exception=True)
        self.perform_create(create_serializer)

        # Browsable API → redirect 303
        if _is_browsable(request):
            url = reverse("careers-list", request=request)
            return Response(status=303, headers={"Location": url})

        # JSON → retorna o Post completo
        post = create_serializer.instance
        data = PostSerializer(post, context={"request": request}).data
        headers = self.get_success_headers(data)
        return Response(data, status=status.HTTP_201_CREATED, headers=headers)

    # ---- cache headers ----
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        latest = Post.objects.aggregate(m=Max("created_datetime"))["m"]
        if latest:
            response["Last-Modified"] = http_date(latest.timestamp())
        response["Cache-Control"] = "no-store"
        return response

    def retrieve(self, request, *args, **kwargs):
        response = super().retrieve(request, *args, **kwargs)
        obj = self.get_object()
        response["Last-Modified"] = http_date(obj.created_datetime.timestamp())
        response["Cache-Control"] = "no-store"
        return response

    # ---- LIKE: GET estado + contagem | POST salva liked/unliked ----
    @action(detail=True, methods=["get", "post"], url_path="like", permission_classes=[permissions.IsAuthenticated])
    def like(self, request, pk=None):
        post = self.get_object()

        if request.method.upper() == "GET":
            liked = post.likes.filter(user=request.user).exists()
            likes_count = post.likes.count()
            return Response({"liked": liked, "likes_count": likes_count}, status=200)

        # POST: {"liked": true|false}
        data = request.data
        liked = None
        if isinstance(data, dict):
            if "liked" in data:
                val = data.get("liked")
                if isinstance(val, bool):
                    liked = val
                elif isinstance(val, str):
                    v = val.lower()
                    if v in ("true", "on", "1", "yes"):
                        liked = True
                    elif v in ("false", "0", "no", ""):
                        liked = False
            else:
                # checkbox desmarcado some do payload no Browsable API → trata como False
                liked = False
        elif isinstance(data, bool):
            liked = data
        elif isinstance(data, str) and data.lower() in ("true", "false"):
            liked = (data.lower() == "true")

        if liked is None:
            return Response(
                {'detail': 'Envie apenas um booleano. Ex.: {"liked": true} ou body "true"/"false".'},
                status=400,
            )

        if liked:
            Like.objects.get_or_create(post=post, user=request.user)
        else:
            Like.objects.filter(post=post, user=request.user).delete()

        likes_count = post.likes.count()

        if _is_browsable(request):
            url = reverse("careers-detail", args=[post.pk], request=request)
            return Response(status=303, headers={"Location": url})

        data = PostSerializer(post, context={"request": request}).data
        data["likes_count"] = likes_count
        return Response(data, status=200)

    # ---- Comentários (idempotência e seq) ----
    @action(detail=True, methods=["post"], url_path="comments", permission_classes=[permissions.IsAuthenticated])
    def comments(self, request, pk=None):
        """
        Cria comentário com:
        - idempotência: bloqueia duplicações idênticas do mesmo usuário em ~8s
        - seq seguro: calcula seq em transação, com retry
        """
        post = self.get_object()

        ser = CommentCreateSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        content = ser.validated_data["content"].strip()
        if not content:
            return Response({"detail": "Conteúdo não pode ser vazio."}, status=400)

        window = timedelta(seconds=8)
        now = timezone.now()

        with transaction.atomic():
            recent = (
                post.comments
                .filter(user=request.user, content=content)
                .order_by("-created_datetime")
                .first()
            )
            if recent and (now - recent.created_datetime) <= window:
                if _is_browsable(request):
                    url = reverse("careers-detail", args=[post.pk], request=request)
                    return Response(status=303, headers={"Location": url})
                return Response(PostSerializer(post, context={"request": request}).data, status=200)

            created = None
            for _ in range(4):
                current_seq = post.comments.aggregate(m=Max("seq"))["m"] or 0
                try:
                    created = Comment.objects.create(
                        post=post,
                        user=request.user,
                        username=request.user.username,
                        content=content,
                        seq=current_seq + 1,
                    )
                    break
                except IntegrityError:
                    continue

            if not created:
                return Response({"detail": "Conflito de concorrência. Tente novamente."}, status=409)

        if _is_browsable(request):
            url = reverse("careers-detail", args=[post.pk], request=request)
            return Response(status=303, headers={"Location": url})

        return Response(PostSerializer(post, context={"request": request}).data, status=201)

    @action(
        detail=True,
        methods=["get", "patch", "delete"],
        url_path=r"comments/(?P<comment_id>\d+)",
        permission_classes=[permissions.IsAuthenticated, IsCommentAuthorOrPostOwnerForUnsafe],
    )
    def comment_detail(self, request, pk=None, comment_id=None):
        post = self.get_object()
        try:
            comment = post.comments.get(seq=comment_id)
        except Comment.DoesNotExist:
            return Response(status=404)

        if request.method.upper() == "GET":
            return Response(
                {"id": comment.seq, "username": comment.username, "content": comment.content},
                status=200,
            )

        # defesa extra além da permission
        is_author_formal = (comment.user_id == request.user.id)
        is_author_legacy = (comment.user_id is None and comment.username == request.user.username)
        is_post_owner = (post.owner_id == request.user.id)
        if not (is_author_formal or is_author_legacy or is_post_owner):
            return Response(status=403)

        if request.method.upper() == "PATCH":
            ser = CommentUpdateSerializer(comment, data=request.data, partial=True)
            ser.is_valid(raise_exception=True)
            new_content = ser.validated_data.get("content", "").strip()
            if not new_content:
                return Response({"detail": "Conteúdo não pode ser vazio."}, status=400)
            comment.content = new_content
            comment.save(update_fields=["content"])
            if _is_browsable(request):
                url = reverse("careers-detail", args=[post.pk], request=request)
                return Response(status=303, headers={"Location": url})
            return Response(PostSerializer(post, context={"request": request}).data, status=200)

        # DELETE
        comment.delete()
        if _is_browsable(request):
            url = reverse("careers-detail", args=[post.pk], request=request)
            return Response(status=303, headers={"Location": url})
        return Response(status=204)
