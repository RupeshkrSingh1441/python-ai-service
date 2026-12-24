
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool
from langgraph.checkpoint.postgres import PostgresSaver

from app.core.config import settings


connection_pool = ConnectionPool(
    conninfo=settings.LANGGRAPH_DATABASE_URL,
    min_size=1,
    max_size=5,
    kwargs={
        "autocommit": True,
        "prepare_threshold": 0,
        "row_factory": dict_row
    },
    open=False
)


def initialize_checkpointer():
    """
    Open the PostgreSQL connection pool if necessary
    and initialize the LangGraph checkpoint schema.
    """

    if connection_pool.closed:
        connection_pool.open()

    checkpointer = PostgresSaver(connection_pool)

    checkpointer.setup()

    return checkpointer


def close_checkpointer():
    """
    Close the PostgreSQL connection pool gracefully.
    """

    if not connection_pool.closed:
        connection_pool.close()
