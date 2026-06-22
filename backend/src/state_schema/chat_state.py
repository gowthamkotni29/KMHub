from langgraph.graph import StateGraph,START,END
from typing import Optional,TypedDict

class ChatState(TypedDict):

    user_message : str
    model_used   : str
    tokens_used  : int
    