# posts/serializers.py
from rest_framework import serializers
from .models import Post, Comment, Like


# ---------- Comentários (nested no Post) ----------
class CommentNestedSerializer(serializers.ModelSerializer):
    """
    Usado dentro do PostSerializer.
    - id = seq (sequência dentro do post)
    - NÃO expõe username (pedido de UX).
    """
    id = serializers.IntegerField(source="seq", read_only=True)

    class Meta:
        model = Comment
        fields = ["id", "content"]
        read_only_fields = ["id", "content"]


class CommentCreateSerializer(serializers.Serializer):
    content = serializers.CharField(allow_blank=False, max_length=10_000)

    def validate_content(self, value: str):
        if not value.strip():
            raise serializers.ValidationError("Conteúdo não pode ser vazio.")
        return value.strip()


class CommentUpdateSerializer(serializers.Serializer):
    content = serializers.CharField(allow_blank=False, max_length=10_000)

    def validate_content(self, value: str):
        if not value.strip():
            raise serializers.ValidationError("Conteúdo não pode ser vazio.")
        return value.strip()


# ---------- Likes ----------
class LikeToggleSerializer(serializers.Serializer):
    liked = serializers.BooleanField()


# ---------- Posts ----------
class PostCreateSerializer(serializers.ModelSerializer):
    """
    Usado no POST /careers/.
    Campos editáveis pelo cliente: title, content.
    owner/username são preenchidos via perform_create no ViewSet.
    """
    class Meta:
        model = Post
        fields = ["title", "content"]

    def validate_title(self, value: str):
        v = value.strip()
        if len(v) < 3:
            raise serializers.ValidationError("Título deve ter pelo menos 3 caracteres.")
        return v

    def validate_content(self, value: str):
        v = value.strip()
        if not v:
            raise serializers.ValidationError("Conteúdo não pode ser vazio.")
        return v


class PostUpdateSerializer(serializers.ModelSerializer):
    """
    Usado no PATCH /careers/{id}/.
    """
    class Meta:
        model = Post
        fields = ["title", "content"]
        extra_kwargs = {"title": {"required": False}, "content": {"required": False}}

    def validate(self, attrs):
        # Se vier title, valida tamanho mínimo
        title = attrs.get("title")
        if title is not None and len(title.strip()) < 3:
            raise serializers.ValidationError({"title": "Título deve ter pelo menos 3 caracteres."})
        # Se vier content, valida não-vazio
        content = attrs.get("content")
        if content is not None and not content.strip():
            raise serializers.ValidationError({"content": "Conteúdo não pode ser vazio."})
        return attrs


class PostSerializer(serializers.ModelSerializer):
    """
    Representação completa do Post para GET/POST de retorno:
    {
        "id": number,
        "username": string,
        "created_datetime": datetime,
        "title": string,
        "content": string,
        "comments": [ { "id": seq, "content": str }, ... ],
        "liked": boolean,           # se o usuário atual curtiu
        "likes_count": number       # total de curtidas
    }
    """
    username = serializers.CharField(read_only=True)
    comments = serializers.SerializerMethodField()
    liked = serializers.SerializerMethodField()
    likes_count = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = [
            "id",
            "username",
            "created_datetime",
            "title",
            "content",
            "comments",
            "liked",
            "likes_count",
        ]
        read_only_fields = [
            "id",
            "username",
            "created_datetime",
            "comments",
            "liked",
            "likes_count",
        ]

    # --- campos derivados ---
    def get_comments(self, obj: Post):
        qs = Comment.objects.filter(post=obj).order_by("seq", "created_datetime", "pk")
        return CommentNestedSerializer(qs, many=True).data

    def get_liked(self, obj: Post) -> bool:
        request = self.context.get("request")
        user = getattr(request, "user", None)
        if not user or not user.is_authenticated:
            return False
        return Like.objects.filter(post=obj, user=user).exists()

    def get_likes_count(self, obj: Post) -> int:
        return Like.objects.filter(post=obj).count()

    # (opcional) Se alguém usar este serializer para criar diretamente,
    # ainda garantimos owner/username via perform_create no ViewSet.
    def create(self, validated_data):
        request = self.context.get("request")
        user = getattr(request, "user", None)
        post = Post.objects.create(
            owner=user if user and user.is_authenticated else None,
            username=user.username if user and user.is_authenticated else "",
            **validated_data,
        )
        return post
