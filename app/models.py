from tortoise.models import Model
from tortoise import fields
from enum import Enum
import uuid
from datetime import datetime


class PostType(str, Enum):
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"


class ReactionType(str, Enum):
    LIKE = "like"
    LOVE = "love"
    HAHA = "haha"
    SAD = "sad"
    ANGRY = "angry"


class User(Model):
    id = fields.UUIDField(pk=True, default=uuid.uuid4)
    alias = fields.CharField(max_length=50)
    avatar = fields.JSONField(default=dict)  # Stocke les données de l'avatar généré
    region = fields.CharField(max_length=100)
    key_hash = fields.CharField(max_length=64, unique=True)  # SHA256 hash of the unique key
    password_hash = fields.CharField(max_length=255, null=True)  # Optional password hash
    device_id = fields.CharField(max_length=255, unique=True)  # Device identifier (unique per device)
    device_fingerprint = fields.CharField(max_length=255, null=True)  # Device fingerprint for security
    device_hash = fields.CharField(max_length=64, null=True)  # DEPRECATED: kept for compatibility
    notification_token = fields.CharField(max_length=255, null=True)
    last_login = fields.DatetimeField(null=True)
    created_at = fields.DatetimeField(auto_now_add=True)

    class Meta:
        table = "users"

    def __str__(self):
        return f"User {self.alias} ({self.id})"


class Post(Model):
    id = fields.UUIDField(pk=True, default=uuid.uuid4)
    user = fields.ForeignKeyField("models.User", related_name="posts")
    type = fields.CharEnumField(PostType, max_length=10)
    content = fields.TextField()
    media_url = fields.CharField(max_length=500, null=True)
    region = fields.CharField(max_length=100)
    created_at = fields.DatetimeField(auto_now_add=True)

    class Meta:
        table = "posts"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Post {self.id} by {self.user.alias}"


class PostReaction(Model):
    id = fields.UUIDField(pk=True, default=uuid.uuid4)
    user = fields.ForeignKeyField("models.User", related_name="reactions")
    post = fields.ForeignKeyField("models.Post", related_name="reactions")
    type = fields.CharEnumField(ReactionType, max_length=10)
    created_at = fields.DatetimeField(auto_now_add=True)

    class Meta:
        table = "post_reactions"
        unique_together = ("user", "post")  # Un utilisateur ne peut réagir qu'une fois par post

    def __str__(self):
        return f"{self.user.alias} {self.type} on {self.post.id}"


class Comment(Model):
    id = fields.UUIDField(pk=True, default=uuid.uuid4)
    post = fields.ForeignKeyField("models.Post", related_name="comments")
    user = fields.ForeignKeyField("models.User", related_name="comments")
    parent_comment = fields.ForeignKeyField("models.Comment", related_name="replies", null=True)
    text = fields.TextField()
    created_at = fields.DatetimeField(auto_now_add=True)

    class Meta:
        table = "comments"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Comment {self.id} by {self.user.alias}"

class PostSave(Model):
    id = fields.UUIDField(pk=True, default=uuid.uuid4)
    user = fields.ForeignKeyField("models.User", related_name="saved_posts")
    post = fields.ForeignKeyField("models.Post", related_name="saves")
    created_at = fields.DatetimeField(auto_now_add=True)

    class Meta:
        table = "post_saves"
        unique_together = ("user", "post")  # Un utilisateur ne peut sauvegarder qu'une fois le même post

    def __str__(self):
        return f"{self.user.alias} saved {self.post.id}"