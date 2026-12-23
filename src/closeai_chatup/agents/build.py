from typing import Any

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph.state import CompiledStateGraph
from langgraph.store.base import BaseStore
from langmem import create_manage_memory_tool, create_search_memory_tool

from closeai_chatup.configs import Settings

SYSTEM_PROMPT: str = "You are a ChatUp assistant. You are a helpful assistant."
RECURSION_LIMIT: int = 10
MEMORY_NAMESPACE: tuple[str, ...] = ("memories", "{langgraph_user_id}")


def build_agent(
    settings: Settings,
    checkpointer: BaseCheckpointSaver[Any],
    store: BaseStore,
) -> CompiledStateGraph:
    model = init_chat_model(
        settings.chat_model,
        api_key=settings.chat_api_key,
    )
    tools = [
        create_manage_memory_tool(namespace=MEMORY_NAMESPACE),
        create_search_memory_tool(namespace=MEMORY_NAMESPACE),
    ]
    agent = create_agent(
        model,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
        checkpointer=checkpointer,
        store=store,
    )
    return agent.with_config(recursion_limit=RECURSION_LIMIT)
