from django.db import models
from django.contrib.auth.models import User

class Post(models.Model):
    username = models.CharField(max_length=150)
    owner = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="posts")
    created_datetime = models.DateTimeField(auto_now_add=True)
    title = models.CharField(max_length=255)
    content = models.TextField()

    class Meta:
        ordering = ['-created_datetime', '-id']

    def __str__(self):
        return f"{self.username}: {self.title}"


class Comment(models.Model):
    post = models.ForeignKey(Post, related_name="comments", on_delete=models.CASCADE)
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="comments")
    username = models.CharField(max_length=150)
    content = models.TextField()
    created_datetime = models.DateTimeField(auto_now_add=True)
    seq = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        ordering = ['-created_datetime', '-id']

    def __str__(self):
        return f"Comment #{self.seq} by {self.username} on Post {self.post_id}"


class Like(models.Model):
    post = models.ForeignKey(Post, related_name="likes", on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="likes")
    created_datetime = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("post","user")
        ordering = ['-created_datetime','-id']
