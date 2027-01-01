from typing import Any

from langchain.agents import create_agent
from langchain.agents.middleware import AgentMiddleware, SummarizationMiddleware, TriggerClause
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph.state import CompiledStateGraph
from langgraph.store.base import BaseStore
from langmem import create_manage_memory_tool, create_search_memory_tool

from closeai_chatup.agents.tools.e2b_tools import build_e2b_tools
from closeai_chatup.agents.execution_route import ExecutionRouteMiddleware
from closeai_chatup.agents.memory_schemas import MemoryType
from closeai_chatup.configs import Settings
from closeai_chatup.prompts import SYSTEM_PROMPT

RECURSION_LIMIT: int = 25
MEMORY_NAMESPACE: tuple[str, ...] = ("memories", "{langgraph_user_id}")
MEMORY_SEARCH_TOOLS: list[tuple[MemoryType, str, str]] = [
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


def add_middlewares(settings: Settings) -> list[AgentMiddleware]:
    middlewares: list[AgentMiddleware] = []

    if settings.compaction_auto_enabled:
        summarization_model = init_chat_model(
            settings.summarization_model,
            api_key=settings.llm_api_key,
        )
        summarization_middleware = SummarizationMiddleware(
            model=summarization_model,
            trigger=[TriggerClause(tokens=settings.compaction_trigger_tokens),
                     TriggerClause(messages=settings.compaction_trigger_messages)],
            keep=("messages", settings.compaction_keep_messages)

        )
        middlewares.append(summarization_middleware)

    if settings.e2b_enabled:
        decision_model = init_chat_model(
            settings.chat_model,
            api_key=settings.llm_api_key,
        )
        middlewares.append(ExecutionRouteMiddleware(decision_model))

    return middlewares


def build_manual_summarization_middleware(settings: Settings) -> SummarizationMiddleware:
    summarization_model = init_chat_model(
        settings.summarization_model,
        api_key=settings.llm_api_key,
    )
    return SummarizationMiddleware(
        model=summarization_model,
        trigger=("messages", settings.compaction_keep_messages + 1),
        keep=("messages", settings.compaction_keep_messages),
    )


def build_agent(
        settings: Settings,
        checkpointer: BaseCheckpointSaver[Any],
        store: BaseStore,
        sandbox_ids: dict[str, str],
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
    for memory_type, tool_name, tool_instructions in MEMORY_SEARCH_TOOLS:
        tools.append(
            create_search_memory_tool(
                namespace=(*MEMORY_NAMESPACE, memory_type),
                name=tool_name,
                instructions=tool_instructions,
            )
        )
    if settings.e2b_enabled:
        tools.extend(build_e2b_tools(settings, sandbox_ids))
    agent = create_agent(
        model=model,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
        checkpointer=checkpointer,
        middleware=add_middlewares(settings),
        store=store,
    )
    return agent.with_config(recursion_limit=RECURSION_LIMIT)
