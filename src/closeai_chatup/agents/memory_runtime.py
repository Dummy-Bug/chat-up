from dataclasses import dataclass

from langchain.chat_models import init_chat_model
from langgraph.store.postgres import PostgresStore
from langchain_core.messages import BaseMessage
from langchain_core.runnables import RunnableConfig
from langmem.reflection import LocalReflectionExecutor
from psycopg import Connection
from psycopg.rows import dict_row

from closeai_chatup.agents.memory_managers import (
    create_episode_executor,
    create_procedural_behavior_executor,
    create_semantic_fact_executor,
    create_user_profile_executor,
)
from closeai_chatup.configs import Settings


@dataclass
class MemoryRuntime:
    settings: Settings
    semantic: LocalReflectionExecutor
    profile: LocalReflectionExecutor
    episodic: LocalReflectionExecutor
    procedural: LocalReflectionExecutor

    @classmethod
    def create_memory_runtime(
        cls,
        settings: Settings,
        store: PostgresStore,
    ) -> "MemoryRuntime":
        model = init_chat_model(
            settings.memory_model,
            api_key=settings.llm_api_key,
        )
        semantic = create_semantic_fact_executor(model, store)
        profile = create_user_profile_executor(model, store)
        episodic = create_episode_executor(model, store)
        procedural = create_procedural_behavior_executor(model, store)
        return cls(settings, semantic, profile, episodic, procedural)

    def schedule_background(
        self,
        messages: list[BaseMessage],
        config: RunnableConfig,
    ) -> None:
        payload = {"messages": messages}
        delay = int(self.settings.memory_debounce_seconds)
        executors = [self.semantic, self.profile, self.episodic, self.procedural]
        for executor in executors:
            executor.submit(payload, config, after_seconds=delay)

    def shutdown(self) -> None:
        executors = [self.semantic, self.profile, self.episodic, self.procedural]
        for executor in executors:
            executor.shutdown()


def create_store(settings: Settings) -> PostgresStore:
    connection = Connection.connect(
        settings.database_url,
        autocommit=True,
        prepare_threshold=0,
        row_factory=dict_row,
    )
    store = PostgresStore(connection)
    store.setup()
    return store
