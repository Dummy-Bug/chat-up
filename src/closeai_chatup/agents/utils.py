from typing import Any

from langchain_core.messages import AIMessage, AnyMessage, BaseMessage, HumanMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import StateSnapshot

_SUMMARY_HEADER = "Here is a summary of the conversation to date:\n\n"


def build_chat_config(user_id: str, thread_id: str) -> RunnableConfig:
    return {
        "configurable": {
            "thread_id": thread_id,
            "langgraph_user_id": user_id,
            "user_id": user_id,
        }
    }


def get_thread_messages(agent: CompiledStateGraph, config: RunnableConfig) -> list[AnyMessage]:
    snapshot: StateSnapshot = agent.get_state(config)
    messages: list[AnyMessage] = (snapshot.values or {}).get("messages", [])
    return messages


def _extract_message_text(message: BaseMessage) -> str:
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


def extract_last_assistant_reply(result: dict[str, Any]) -> str:
    for message in reversed(result["messages"]):
        if not isinstance(message, AIMessage):
            continue
        text = _extract_message_text(message).strip()
        if text:
            return text
    return ""


def checkpoint_messages_to_chat(messages: list[AnyMessage]) -> list[dict[str, str]]:
    output: list[dict[str, str]] = []

    for message in messages:

        if isinstance(message, HumanMessage):

            if is_summarization_message(message):
                continue

            text = _extract_message_text(message)
            if text.strip():
                output.append({"role": "user", "content": text})

        elif isinstance(message, AIMessage):

            text = _extract_message_text(message)
            if text.strip():
                output.append({"role": "assistant", "content": text})

    return output


def is_summarization_message(message: BaseMessage) -> bool:
    if not isinstance(message, HumanMessage):
        return False

    source = (message.additional_kwargs or {}).get("lc_source")
    return source == "summarization"


def extract_compaction_summary(messages: list[AnyMessage]) -> str | None:
    for message in messages:

        if not is_summarization_message(message):
            continue

        text: str = _extract_message_text(message)

        if text.startswith(_SUMMARY_HEADER):
            text = text[len(_SUMMARY_HEADER):].strip()

        return text
    return None
