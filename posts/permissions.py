from rest_framework.permissions import BasePermission, SAFE_METHODS
from posts.models import Post, Comment


class IsAuthenticatedOrReadOnly(BasePermission):
    """
    Leitura pública; escrita exige login.
    """
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_authenticated)


class IsPostOwner(BasePermission):
    """
    Para UPDATE/PATCH/DELETE do Post: somente o dono do post.
    """
    def has_object_permission(self, request, view, obj):
        if not request.user or not request.user.is_authenticated:
            return False
        return getattr(obj, "owner_id", None) == getattr(request.user, "id", None)


class IsCommentAuthorOrPostOwnerForUnsafe(BasePermission):
    """
    Em /careers/{id}/comments/{comment_id}/:
    - GET: permitir (view já exige auth).
    - PATCH/DELETE: permitir se for o autor do comentário OU dono do post.

    Regras de autoria:
    - autor formal: comment.user_id == request.user.id
    - autor legado: comment.user is None E comment.username == request.user.username
    """
    def has_permission(self, request, view):
        # GET pode mostrar (a view já exige autenticação)
        if request.method in SAFE_METHODS:
            return True

        user = getattr(request, "user", None)
        if not user or not user.is_authenticated:
            return False

        # Checar direto no banco (evita dependência de get_object() e side-effects).
        post_id = view.kwargs.get("pk")
        comment_id = view.kwargs.get("comment_id")
        if not post_id or not comment_id:
            return False

        try:
            post = Post.objects.only("id", "owner_id").get(pk=post_id)
            comment = Comment.objects.only("id", "user_id", "username", "post_id").get(
                post_id=post.id, seq=comment_id
            )
        except (Post.DoesNotExist, Comment.DoesNotExist):
            return False

        is_author_formal = (comment.user_id == user.id)
        is_author_legacy  = (comment.user_id is None and comment.username == user.username)
        is_post_owner     = (post.owner_id == user.id)

        return is_author_formal or is_author_legacy or is_post_owner

    def has_object_permission(self, request, view, obj):
        # reforço defensivo; o Browsable API já escondeu os forms via has_permission
        return self.has_permission(request, view)
