from psycopg import Connection
from psycopg.rows import DictRow, dict_row
from psycopg_pool import ConnectionPool

from closeai_chatup.configs import Settings


def create_pool(settings: Settings) -> ConnectionPool[Connection[DictRow]]:
    return ConnectionPool(
        conninfo=settings.database_url,
        connection_class=Connection[DictRow],
        min_size=settings.pool_min_size,
        max_size=settings.pool_max_size,
        open=settings.pool_open,
        kwargs={"row_factory": dict_row},
    )
