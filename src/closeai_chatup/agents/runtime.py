from dataclasses import dataclass
from typing import Any

from langchain_core.messages import HumanMessage, BaseMessage
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph.state import CompiledStateGraph
from langgraph.store.postgres import PostgresStore
from langgraph.types import StateSnapshot
from psycopg import Connection
from psycopg.rows import dict_row

from closeai_chatup.agents.build import build_agent
from closeai_chatup.agents.memory_runtime import MemoryRuntime, create_store
from closeai_chatup.agents.memory_schemas import MemoryType
from closeai_chatup.agents.utils import (
    build_chat_config,
    checkpoint_messages_to_chat,
    extract_compaction_summary,
    extract_last_assistant_reply,
)
from closeai_chatup.configs import Settings

_MEMORY_SEARCH_LIMIT = 50


@dataclass
class AppRuntime:
    settings: Settings
    checkpointer: PostgresSaver
    store: PostgresStore
    memory_runtime: MemoryRuntime
    agent: CompiledStateGraph

    @classmethod
    def create_app_runtime(cls, settings: Settings) -> "AppRuntime":
        connection = Connection.connect(
            settings.database_url,
            autocommit=True,
            prepare_threshold=0,
            row_factory=dict_row,
        )
        checkpointer = PostgresSaver(connection)
        checkpointer.setup()
        store = create_store(settings)
        memory_runtime = MemoryRuntime.create_memory_runtime(settings, store)
        agent = build_agent(settings, checkpointer, store)
        return cls(settings, checkpointer, store, memory_runtime, agent)

    def chat(self, user_id: str, thread_id: str, message: str) -> str:
        chat_config = build_chat_config(user_id, thread_id)
        result = self.agent.invoke(
            {"messages": [HumanMessage(content=message)]},
            chat_config,
        )
        self.memory_runtime.schedule_background(result["messages"], chat_config)
        return extract_last_assistant_reply(result)

    def get_chat_history(self, user_id: str, thread_id: str) -> list[dict[str, str]]:
        chat_config = build_chat_config(user_id, thread_id)
        snapshot: StateSnapshot = self.agent.get_state(chat_config)
        messages = snapshot.values.get("messages", [])
        return checkpoint_messages_to_chat(messages)

    def list_memories_by_type(
        self,
        user_id: str,
        memory_type: MemoryType,
        limit: int = _MEMORY_SEARCH_LIMIT,
    ) -> list[dict[str, Any]]:
        namespace = ("memories", user_id, memory_type)
        items = self.store.search(namespace, limit=limit)
        values: list[dict[str, Any]] = []
        for item in items:
            values.append(item.dict())
        return values

    def list_memories(
        self,
        user_id: str,
        limit: int = _MEMORY_SEARCH_LIMIT,
    ) -> dict[str, list[dict[str, Any]]]:
        memories: dict[str, list[dict[str, Any]]] = {}
        memory_types: list[MemoryType] = [
            "semantic",
            "episodes",
            "profile",
            "procedural",
        ]
        for memory_type in memory_types:
            memories[memory_type] = self.list_memories_by_type(
                user_id, memory_type, limit
            )
        return memories

    def close(self) -> None:
        self.memory_runtime.shutdown()
        self.checkpointer.conn.close()
        self.store.conn.close()

    def get_compaction_summary(self, user_id: str, thread_id: str) -> str | None:
        config: RunnableConfig = build_chat_config(user_id, thread_id)
        snapshot: StateSnapshot = self.agent.get_state(config)
        messages: list[BaseMessage] = (snapshot.values or {}).get("messages", [])
        return extract_compaction_summary(messages)
