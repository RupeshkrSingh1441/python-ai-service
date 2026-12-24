from app.core.langgraph_checkpointer import (
    initialize_checkpointer,
    close_checkpointer
)


try:
    print("Initializing PostgreSQL checkpointer...")

    checkpointer = initialize_checkpointer()

    print("PostgreSQL checkpointer initialized successfully!")

    print("Checkpointer type:", type(checkpointer).__name__)

finally:
    close_checkpointer()
    print("PostgreSQL connection pool closed.")