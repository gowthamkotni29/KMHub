from typing import Optional, TypedDict, List,Literal
from langchain_core.documents import Document
import datetime

class AgentState(TypedDict):
    current_step: Optional[str]
    next_action : Optional[str]
    file_path : Optional[str]
    file_name : Optional[str]
    file_size : Optional[int]
    chat_query : Optional[str]