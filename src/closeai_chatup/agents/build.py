from typing import Any

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph.state import CompiledStateGraph

from closeai_chatup.configs import Settings

SYSTEM_PROMPT: str = "You are a ChatUp assistant. You are a helpful assistant."
RECURSION_LIMIT: int = 10


def build_agent(
    settings: Settings,
    checkpointer: BaseCheckpointSaver[Any],
) -> CompiledStateGraph:
    model = init_chat_model(
        settings.chat_model,
        api_key=settings.chat_api_key,
    )
    agent = create_agent(
        model,
        system_prompt=SYSTEM_PROMPT,
        checkpointer=checkpointer,
    )
    return agent.with_config(recursion_limit=RECURSION_LIMIT)
