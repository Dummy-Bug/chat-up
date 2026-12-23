from langchain_core.messages import HumanMessage
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import StateSnapshot
from psycopg import Connection
from psycopg.rows import dict_row

from closeai_chatup.agents.build import build_agent
from closeai_chatup.agents.memory_runtime import MemoryRuntime
from closeai_chatup.agents.utils import (
    build_chat_config,
    checkpoint_messages_to_chat,
    extract_last_assistant_reply,
)
from closeai_chatup.configs import Settings


class AppRuntime:
    def __init__(
            self,
            settings: Settings,
            checkpointer: PostgresSaver,
            memory_runtime: MemoryRuntime,
            agent: CompiledStateGraph
    ) -> None:
        self.settings = settings
        self.checkpointer = checkpointer
        self.memory_runtime = memory_runtime
        self.agent = agent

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
        memory_runtime = MemoryRuntime.create_memory_runtime(settings)
        agent = build_agent(settings, checkpointer, memory_runtime.store)
        return cls(settings, checkpointer, memory_runtime, agent)

    def chat(self, user_id: str, thread_id: str, message: str) -> str:
        chat_config = build_chat_config(user_id, thread_id)
        result = self.agent.invoke(
            {"messages": [HumanMessage(content=message)]},
            chat_config,
        )
        return extract_last_assistant_reply(result)

    def get_chat_history(self, user_id: str, thread_id: str) -> list[dict[str, str]]:
        chat_config = build_chat_config(user_id, thread_id)
        snapshot: StateSnapshot = self.agent.get_state(chat_config)
        messages = snapshot.values.get("messages", [])
        return checkpoint_messages_to_chat(messages)
