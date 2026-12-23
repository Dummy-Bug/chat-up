from typing import Any

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langchain_core.runnables import RunnableConfig


def build_chat_config(user_id: str, thread_id: str) -> RunnableConfig:
    return {
        "configurable": {
            "thread_id": thread_id,
            "langgraph_user_id": user_id,
            "user_id": user_id,
        }
    }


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


def checkpoint_messages_to_chat(messages: list[BaseMessage]) -> list[dict[str, str]]:
    output: list[dict[str, str]] = []

    for message in messages:

        if isinstance(message, HumanMessage):

            text = _extract_message_text(message)
            if text.strip():
                output.append({"role": "user", "content": text})

        elif isinstance(message, AIMessage):

            text = _extract_message_text(message)
            if text.strip():
                output.append({"role": "assistant", "content": text})

    return output
