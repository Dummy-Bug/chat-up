from functools import lru_cache

from fastapi import HTTPException, status
from langchain.chat_models import init_chat_model
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from psycopg import Connection
from psycopg.rows import DictRow
from psycopg_pool import ConnectionPool

from closeai_chatup.configs import Settings
from closeai_chatup.repositories import threads as threads_repository

SYSTEM_PROMPT: str = "You are a ChatUp assistant. You are a helpful assistant."

_mem: dict[tuple[str, str], list[BaseMessage]] = {}


@lru_cache
def get_chat_model() -> BaseChatModel:
    settings = Settings()
    return init_chat_model(
        settings.chat_model,
        model_provider=settings.chat_provider,
        api_key=settings.chat_api_key,
    )


def chat_once(
    pool: ConnectionPool[Connection[DictRow]],
    user_id: str,
    thread_id: str,
    message: str,
) -> dict[str, str]:
    thread = threads_repository.get_thread(pool, thread_id, user_id)
    if thread is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Thread not found.",
        )

    key = (user_id, thread_id)
    if key not in _mem:
        _mem[key] = [SystemMessage(content=SYSTEM_PROMPT)]
    messages = _mem[key]
    messages.append(HumanMessage(content=message))

    response = get_chat_model().invoke(messages)
    if isinstance(response.content, str):
        text = response.content
        messages.append(response)
    else:
        text = str(response.content)
        messages.append(AIMessage(content=text))

    return {"text": text, "thread_id": thread_id}
