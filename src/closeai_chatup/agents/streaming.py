import json
from enum import StrEnum
from typing import Any, Iterator

from langchain_core.messages import AIMessage, ToolMessage, BaseMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import StateSnapshot

from closeai_chatup.agents.utils import (
    _extract_message_text,
    extract_compaction_summary,
    extract_last_assistant_reply,
)


class SSEEventType(StrEnum):
    STREAM_START = "stream_start"
    STREAM_END = "stream_end"
    STREAM_ERROR = "stream_error"

    STATUS_UPDATE = "status_update"

    REPLY_START = "reply_start"
    REPLY_CHUNK = "reply_chunk"

    TOOL_CALL = "tool_call"
    TOOL_RESPONSE = "tool_response"

    COMPACTION = "compaction"


def _emit(event: dict[str, Any]) -> str:
    return f"data: {json.dumps(event, ensure_ascii=False)}\n\n"


def _tool_args_to_str(args: Any) -> str:
    if args is None:
        return ""
    if isinstance(args, str):
        return args
    try:
        return json.dumps(args, ensure_ascii=False)
    except TypeError:
        return str(args)


def iter_chat_sse_events(
        agent: CompiledStateGraph,
        user_message: str,
        config: RunnableConfig,
        thread_id: str,
) -> Iterator[str]:
    yield _emit({"type": SSEEventType.STREAM_START})
    yield _emit({"type": SSEEventType.STATUS_UPDATE, "message": "Thinking..."})

    started_token: bool = False

    prior_snapshot: StateSnapshot = agent.get_state(config)
    prior_messages: list[BaseMessage] = (prior_snapshot.values or {}).get("messages", [])
    message_count = len(prior_messages) + 1

    try:
        for mode, data in agent.stream(
                input={"messages": [{"role": "user", "content": user_message}]},
                config=config,
                stream_mode=["messages", "updates"], ):

            if mode == "messages":

                if not isinstance(data, tuple):
                    continue
                message, _meta = data
                if not isinstance(message, AIMessage):
                    continue

                text = _extract_message_text(message)
                if not text:
                    continue

                if not started_token:
                    started_token = True
                    yield _emit({"type": SSEEventType.REPLY_START})
                yield _emit({"type": SSEEventType.REPLY_CHUNK, "content": text})
                continue

            if mode != "updates" or not isinstance(data, dict):
                continue

            for update in data.values():

                if not update:
                    continue

                messages: list[BaseMessage] = update.get("messages", [])

                summary: str | None = extract_compaction_summary(messages)
                if summary is not None:
                    messages_after: int = len(messages) - 1
                    yield _emit(
                        {
                            "type": SSEEventType.COMPACTION,
                            "trigger": "auto",
                            "messages_before": message_count,
                            "messages_after": messages_after,
                            "summary_preview": summary[:240],
                        }
                    )
                    message_count = messages_after
                    continue

                message_count += len(messages)

                for message in messages:

                    if isinstance(message, AIMessage):

                        for call in message.tool_calls or []:
                            yield _emit(
                                {
                                    "type": SSEEventType.TOOL_CALL,
                                    "id": call.get("id") or "",
                                    "name": call.get("name") or "",
                                    "args_summary": _tool_args_to_str(call.get("args"))
                                })
                    elif isinstance(message, ToolMessage):
                        yield _emit(
                            {
                                "type": SSEEventType.TOOL_RESPONSE,
                                "id": message.tool_call_id,
                                "name": message.name or "",
                                "preview": _extract_message_text(message),
                            }
                        )

        snapshot: StateSnapshot = agent.get_state(config)
        yield _emit(
            {
                "type": SSEEventType.STREAM_END,
                "reply": extract_last_assistant_reply(snapshot.values),
                "thread_id": thread_id,
            }
        )
    except Exception as exc:
        yield _emit({"type": SSEEventType.STREAM_ERROR, "message": str(exc)})
