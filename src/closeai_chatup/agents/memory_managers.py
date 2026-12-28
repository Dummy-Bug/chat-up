from langchain_core.language_models import BaseChatModel
from langgraph.store.base import BaseStore
from langmem import ReflectionExecutor, create_memory_store_manager
from langmem.reflection import LocalReflectionExecutor

from closeai_chatup.agents.memory_schemas import (
    Episode,
    MemoryType,
    ProceduralBehavior,
    SemanticFact,
    UserProfile,
)
from closeai_chatup.prompts import MANAGER_INSTRUCTIONS

EPISODE_NAMESPACE: tuple[str, str, MemoryType] = ("memories", "{langgraph_user_id}", "episodes")
USER_PROFILE_NAMESPACE: tuple[str, str, MemoryType] = ("memories", "{langgraph_user_id}", "profile")
SEMANTIC_FACT_NAMESPACE: tuple[str, str, MemoryType] = ("memories", "{langgraph_user_id}", "semantic")
PROCEDURAL_NAMESPACE: tuple[str, str, MemoryType] = ("memories", "{langgraph_user_id}", "procedural")


def create_episode_executor(model: BaseChatModel, store: BaseStore) -> LocalReflectionExecutor:
    manager = create_memory_store_manager(
        model,
        instructions=MANAGER_INSTRUCTIONS,
        schemas=[Episode],
        namespace=EPISODE_NAMESPACE,
        store=store,
    )
    return ReflectionExecutor(manager, store=store)


def create_user_profile_executor(model: BaseChatModel, store: BaseStore) -> LocalReflectionExecutor:
    manager = create_memory_store_manager(
        model,
        instructions=MANAGER_INSTRUCTIONS,
        schemas=[UserProfile],
        default=UserProfile(),
        enable_inserts=False,
        namespace=USER_PROFILE_NAMESPACE,
        store=store,
    )
    return ReflectionExecutor(manager, store=store)


def create_semantic_fact_executor(model: BaseChatModel, store: BaseStore) -> LocalReflectionExecutor:
    manager = create_memory_store_manager(
        model,
        instructions=MANAGER_INSTRUCTIONS,
        schemas=[SemanticFact],
        namespace=SEMANTIC_FACT_NAMESPACE,
        store=store,
    )
    return ReflectionExecutor(manager, store=store)


def create_procedural_behavior_executor(model: BaseChatModel, store: BaseStore) -> LocalReflectionExecutor:
    manager = create_memory_store_manager(
        model,
        instructions=MANAGER_INSTRUCTIONS,
        schemas=[ProceduralBehavior],
        default=ProceduralBehavior(rules=""),
        enable_inserts=False,
        namespace=PROCEDURAL_NAMESPACE,
        store=store,
    )
    return ReflectionExecutor(manager, store=store)
