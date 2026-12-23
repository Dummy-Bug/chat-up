from typing import Any

from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph.state import CompiledStateGraph
from psycopg import Connection
from psycopg.rows import dict_row

from closeai_chatup.agents.build import build_agent
from closeai_chatup.configs import Settings


class AppRuntime:
    def __init__(
            self,
            settings: Settings,
            checkpointer: PostgresSaver,
            agent: CompiledStateGraph
    ) -> None:
        self.settings = settings
        self.checkpointer = checkpointer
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
        agent = build_agent(settings, checkpointer)
        return cls(settings, checkpointer, agent)

    def chat(self, user_id: str, thread_id: str, message: str) -> str:
        chat_config: RunnableConfig = {
            "configurable": {
                "thread_id": thread_id,
                "langgraph_user_id": user_id,
                "user_id": user_id,
            }
        }
        result = self.agent.invoke(
            {"messages": [HumanMessage(content=message)]},
            chat_config,
        )
        return _extract_last_assistant_reply(result)


def _extract_message_text(message: AIMessage) -> str:
    content: str | list[str | dict[Any, Any]] = message.content
    if isinstance(content, str):
        return content
    parts: list[str] = []
    for block in content:
        if isinstance(block, str):
            parts.append(block)
        elif block.get("type") == "text":
            parts.append(str(block.get("text", "")))
    return "\n".join(parts)


def _extract_last_assistant_reply(result: dict[str, Any]) -> str:
    for message in reversed(result["messages"]):
        if not isinstance(message, AIMessage):
            continue
        text = _extract_message_text(message).strip()
        if text:
            return text
    return ""
