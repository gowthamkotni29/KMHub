from typing import Optional, TypedDict, List
from langchain_core.documents import Document
import datetime


class UploadState(TypedDict):
    file_name: Optional[str]
    file_size: Optional[float]
    file_extension: Optional[str]
    file_path: str

    title: Optional[str]
    author: Optional[str]
    pages: Optional[int]
    created_date: Optional[datetime.datetime]

    semantic_chunks: Optional[List[Document]]
    recursive_chunks: Optional[List[Document]]
    total_chunks: Optional[int]

    uploaded_chunks: Optional[int]
    total_batches: Optional[int]

    collection_name: Optional[str]
    embedding_model: Optional[str]
    embedding_dimension: Optional[int]
    embedding_status: Optional[str]

    tokens_processed: Optional[int]
    chunking_time: Optional[float]
    embedding_time: Optional[float]
    vector_upload_time: Optional[float]
    processing_time: Optional[float]

    start_time: datetime.datetime
    end_time: Optional[datetime.datetime]