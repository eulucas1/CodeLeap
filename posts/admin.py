from django.contrib import admin
from .models import Post, Comment, Like

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display=("id","username","owner","title","created_datetime")
    search_fields=("username","title","content")

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display=("id","post","seq","username","user","created_datetime")

@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display=("id","post","user","created_datetime")
