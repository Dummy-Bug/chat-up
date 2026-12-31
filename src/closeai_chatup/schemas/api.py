from pydantic import BaseModel, Field
from typing import Any, Literal

from closeai_chatup.agents.memory_schemas import MemoryType


class LoginRequest(BaseModel):
    user_id: str = Field(..., description="The user ID")
    display_name: str = Field(..., description="The display name")


class UserResponse(BaseModel):
    user_id: str = Field(..., description="The user ID")
    display_name: str = Field(..., description="The display name")


class ThreadCreate(BaseModel):
    title: str = Field("New Thread", description="The title of the thread")


class ThreadUpdate(BaseModel):
    title: str = Field(..., description="The title of the thread")


class ThreadResponse(BaseModel):
    thread_id: str = Field(..., description="The thread ID")
    title: str = Field(..., description="The title of the thread")
    created_at: str | None = Field(None, description="The creation timestamp")
    updated_at: str | None = Field(None, description="The last update timestamp")


class MessageItem(BaseModel):
    role: Literal["user", "assistant"] = Field(..., description="The role of the message")
    content: str = Field(..., description="The content of the message")


class MessageResponse(BaseModel):
    thread_id: str = Field(..., description="The thread ID")
    messages: list[MessageItem]


class ChatRequest(BaseModel):
    message: str = Field(..., description="The message to send")


class ChatResponse(BaseModel):
    reply: str = Field(..., description="The reply to the message")
    thread_id: str = Field(..., description="The thread ID")


class MemoryListResponse(BaseModel):
    semantic: list[dict[str, Any]] = Field(..., description="The semantic memory")
    episodes: list[dict[str, Any]] = Field(..., description="The episodes memory")
    profile: list[dict[str, Any]] = Field(..., description="The profile memory")
    procedural: list[dict[str, Any]] = Field(..., description="The procedural memory")


class MemoryByTypeResponse(BaseModel):
    memory_type: MemoryType = Field(..., description="The memory bucket queried")
    items: list[dict[str, Any]] = Field(
        ..., description="Store items for this memory type"
    )

class CompactionSummaryResponse(BaseModel):
    thread_id: str = Field(..., description="The thread ID")
    has_compaction: bool = Field(..., description="Whether a compaction summary exists")
    summary: str | None = Field(None, description="The latest compaction summary")


class CompactThreadResponse(BaseModel):
    thread_id: str = Field(..., description="The thread ID")
    compacted: bool = Field(..., description="Whether the thread was compacted")
    trigger: str = Field(..., description="What started the compaction")
    messages_before: int = Field(..., description="Messages in the thread before compaction")
    messages_after: int = Field(..., description="Messages in the thread after compaction")
    summary_preview: str = Field(..., description="The first characters of the summary")
    summary: str = Field(..., description="The full summary")
    detail: str = Field(..., description="A message for the user when nothing was compacted")
