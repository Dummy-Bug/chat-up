from typing import Any

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph.state import CompiledStateGraph
from langgraph.store.base import BaseStore
from langmem import create_manage_memory_tool, create_search_memory_tool

from closeai_chatup.agents.memory_schemas import MemoryType
from closeai_chatup.configs import Settings

SYSTEM_PROMPT: str = "You are a ChatUp assistant. You are a helpful assistant."
RECURSION_LIMIT: int = 10
MEMORY_NAMESPACE: tuple[str, ...] = ("memories", "{langgraph_user_id}")
SEARCH_TOOLS: list[tuple[MemoryType, str, str]] = [
    (
        "semantic",
        "search_semantic_memory",
        "Search facts and preferences about the user, such as their pets, allergies or favourite languages.",
    ),
    (
        "episodes",
        "search_episodes_memory",
        "Search past episodes: situations the user went through and how they were handled.",
    ),
    (
        "profile",
        "search_profile_memory",
        "Search the user's profile: name, location, occupation and interests.",
    ),
    (
        "procedural",
        "search_procedural_memory",
        "Search how to behave and how to format replies for this user.",
    ),
]


def build_agent(
    settings: Settings,
    checkpointer: BaseCheckpointSaver[Any],
    store: BaseStore,
) -> CompiledStateGraph:
    model = init_chat_model(
        settings.chat_model,
        api_key=settings.llm_api_key,
    )
    tools = [
        create_manage_memory_tool(
            namespace=(*MEMORY_NAMESPACE, "semantic"),
            name="manage_semantic_memory",
        ),
    ]
    for memory_type, tool_name, tool_instructions in SEARCH_TOOLS:
        tools.append(
            create_search_memory_tool(
                namespace=(*MEMORY_NAMESPACE, memory_type),
                name=tool_name,
                instructions=tool_instructions,
            )
        )
    agent = create_agent(
        model,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
        checkpointer=checkpointer,
        store=store,
    )
    return agent.with_config(recursion_limit=RECURSION_LIMIT)
