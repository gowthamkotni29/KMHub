from src.state_schema.agentic_state import AgentState
from src.state_schema.upload_state import UploadState

from .upload_flow import upload_workflow
from .chat_flow import chat_workflow

from langgraph.graph import StateGraph, START, END

def router_function(state: AgentState) -> str:
    try:

        file_path = state.get("file_path")

        if file_path:
            return "upload"

        chat_query = state.get("chat_query")

        if chat_query:
            return "chat"

        return "end"

    except Exception as e:
        print(f"Routing error: {e}")
        raise


def invoke_upload_workflow(state: AgentState):

    try:

        workflow = upload_workflow()

        state["current_step"] = "Upload"

        upload_state = UploadState(
            file_path=state["file_path"],
            file_name=state["file_name"],
            embedding_status="PENDING"
        )

        result = workflow.invoke(upload_state)

        state["embedding_status"] = result.get(
            "embedding_status",
            "UNKNOWN"
        )

        state["uploaded_chunks"] = result.get(
            "uploaded_chunks",
            0
        )

        state["total_chunks"] = result.get(
            "total_chunks",
            0
        )

        state["next_action"] = "COMPLETED"

        return state

    except Exception as e:

        print(f"Upload workflow error: {e}")

        state["next_action"] = "FAILED"

        raise


def invoke_chat_workflow(state: AgentState):

    try:

        workflow = chat_workflow()

        state["current_step"] = "Chat"

        result = workflow.invoke(state)

        state["next_action"] = "COMPLETED"

        return result

    except Exception as e:

        print(f"Chat workflow error: {e}")

        state["next_action"] = "FAILED"

        raise


def agentic_workflow():

    graph = StateGraph(AgentState)

    graph.add_node(
        "upload_workflow",
        invoke_upload_workflow
    )

    graph.add_node(
        "chat_workflow",
        invoke_chat_workflow
    )

    graph.add_conditional_edges(
        START,
        router_function,
        {
            "upload": "upload_workflow",
            "chat": "chat_workflow",
            "end": END
        }
    )

    graph.add_edge(
        "upload_workflow",
        END
    )

    graph.add_edge(
        "chat_workflow",
        END
    )

    return graph.compile()