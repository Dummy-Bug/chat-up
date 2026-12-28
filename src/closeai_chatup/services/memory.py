from typing import Any

from closeai_chatup.agents.runtime import AppRuntime
from closeai_chatup.agents.memory_schemas import MemoryType


def list_memories(
    runtime: AppRuntime,
    user_id: str,
) -> dict[str, list[dict[str, Any]]]:
    return runtime.list_memories(user_id)


def list_memories_by_type(
    runtime: AppRuntime,
    user_id: str,
    memory_type: MemoryType,
) -> list[dict[str, Any]]:
    return runtime.list_memories_by_type(user_id, memory_type)
