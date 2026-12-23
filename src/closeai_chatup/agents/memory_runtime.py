from langgraph.store.postgres import PostgresStore
from psycopg import Connection
from psycopg.rows import dict_row

from closeai_chatup.configs import Settings


class MemoryRuntime:
    def __init__(self, settings: Settings, store: PostgresStore) -> None:
        self.settings = settings
        self.store = store

    @classmethod
    def create_memory_runtime(cls, settings: Settings) -> "MemoryRuntime":
        connection = Connection.connect(
            settings.database_url,
            autocommit=True,
            prepare_threshold=0,
            row_factory=dict_row,
        )
        store = PostgresStore(connection)
        store.setup()
        return cls(settings, store)
