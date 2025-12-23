from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID
from app.models import PostType, ReactionType


# User Schemas
class UserCreate(BaseModel):
    alias: Optional[str] = Field(None, min_length=3, max_length=50)
    region: str = Field(..., min_length=2, max_length=100)
    avatar: Optional[Dict[str, Any]] = None
    notification_token: Optional[str] = None


class UserResponse(BaseModel):
    id: UUID
    alias: str
    avatar: Dict[str, Any]
    region: str
    created_at: datetime

    class Config:
        from_attributes = True


# Post Schemas
class PostCreate(BaseModel):
    type: PostType
    content: str = Field(..., min_length=1, max_length=2000)
    media_url: Optional[str] = None
    region: str = Field(..., min_length=2, max_length=100)


class PostResponse(BaseModel):
    id: UUID
    user: UserResponse
    type: PostType
    content: str
    media_url: Optional[str]
    region: str
    created_at: datetime
    reactions_count: int = 0
    comments_count: int = 0
    user_reaction: Optional[ReactionType] = None

    class Config:
        from_attributes = True


# Reaction Schemas
class ReactionCreate(BaseModel):
    type: ReactionType


class ReactionResponse(BaseModel):
    id: UUID
    user: UserResponse
    type: ReactionType
    created_at: datetime

    class Config:
        from_attributes = True


# Comment Schemas
class CommentCreate(BaseModel):
    text: str = Field(..., min_length=1, max_length=1000)
    parent_comment_id: Optional[UUID] = None


class CommentResponse(BaseModel):
    id: UUID
    user: UserResponse
    text: str
    parent_comment_id: Optional[UUID]
    created_at: datetime
    replies_count: int = 0

    class Config:
        from_attributes = True


# Feed Schemas
class FeedResponse(BaseModel):
    posts: List[PostResponse]
    has_more: bool
    next_cursor: Optional[str] = None


# Stats Schemas
class UserStats(BaseModel):
    posts_count: int
    reactions_received: int
    comments_received: int