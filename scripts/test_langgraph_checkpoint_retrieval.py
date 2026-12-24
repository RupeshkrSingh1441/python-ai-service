
from app.workflows.legal_review_graph import legal_review_graph


thread_id = "test-legal-review-001"

config = {
    "configurable": {
        "thread_id": thread_id
    }
}

print("Retrieving saved LangGraph checkpoint...")

snapshot = legal_review_graph.get_state(config)

print("\n========== SAVED WORKFLOW STATE ==========")

print("Thread ID:", thread_id)
print("Current Step:", snapshot.values.get("current_step"))
print("Workflow Status:", snapshot.values.get("workflow_status"))
print("Document ID:", snapshot.values.get("document_id"))
print(
    "Document Type:",
    snapshot.values.get("classification_result", {}).get("document_type")
)

print("\nCheckpoint ID:", snapshot.config["configurable"]["checkpoint_id"])

assert snapshot.values.get("workflow_status") == "completed"

print("\nCheckpoint retrieval test passed!")
