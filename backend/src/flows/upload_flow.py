from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    UnstructuredWordDocumentLoader
)

from src.state_schema.upload_state import UploadState
from src.utils import embedding_model, vector_store

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_experimental.text_splitter import SemanticChunker
from langchain_core.documents import Document

from concurrent.futures import ThreadPoolExecutor, as_completed

from langgraph.graph import StateGraph, START, END
from langgraph.config import get_stream_writer

import logging
import datetime
import time

logger = logging.getLogger("log")

semantic_splitter = SemanticChunker(
    embeddings=embedding_model,
    min_chunk_size=500,
    breakpoint_threshold_type="standard_deviation",
    breakpoint_threshold_amount=1.0
)

splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=80,
    separators=["\n\n", "\n", ".", "!", "?", " ", ""]
)


def load_file(state: UploadState):
    """Load and chunk the file"""
    
    writer = get_stream_writer()

    try:
        state["start_time"] = datetime.datetime.now()

        file_name = state["file_name"]
        file_path = state["file_path"]

        logger.info("Loading file: %s", file_name)

        writer({
            "status": f"Loading file: {file_name}"
        })

        # Load documents based on file type
        if file_name.endswith(".pdf"):
            documents = PyPDFLoader(file_path=file_path).load()
        elif file_name.endswith(".txt"):
            documents = TextLoader(file_path=file_path).load()
        elif file_name.endswith(".docx"):
            documents = UnstructuredWordDocumentLoader(file_path=file_path).load()
        else:
            raise ValueError(f"Unsupported file type: {file_name}")

        logger.info("Loaded %s document(s)", len(documents))

        writer({
            "status": f"Loaded {len(documents)} document(s)"
        })

        chunk_start = time.time()

        writer({
            "status": "Creating semantic chunks..."
        })

        # Create semantic chunks
        semantic_chunks = semantic_splitter.create_documents(
            texts=[doc.page_content for doc in documents],
            metadatas=[doc.metadata for doc in documents]
        )

        writer({
            "status": "Creating recursive chunks..."
        })

        # Create recursive chunks from semantic chunks
        recursive_chunks = []
        for chunk in semantic_chunks:
            recursive_chunks.extend(splitter.split_documents([chunk]))

        state["semantic_chunks"] = semantic_chunks
        state["recursive_chunks"] = recursive_chunks
        state["total_chunks"] = len(recursive_chunks)
        state["chunking_time"] = time.time() - chunk_start
        state["embedding_status"] = "CHUNKED"

        writer({
            "status": f"Chunking completed. Created {len(recursive_chunks)} chunks"
        })

        logger.info("Created %s semantic chunks", len(semantic_chunks))
        logger.info("Created %s recursive chunks", len(recursive_chunks))

        return state

    except Exception as e:
        state["embedding_status"] = "FAILED"
        logger.exception("Error occurred while loading file")
        writer({
            "status": f"File processing failed: {str(e)}"
        })
        raise


def split_into_batches(state: UploadState):
    """Upload chunks to vector store in batches - SYNCHRONOUS"""
    
    writer = get_stream_writer()

    try:
        documents = state["recursive_chunks"]

        if not documents:
            raise ValueError("No chunks available for upload")

        batch_size = 50
        uploaded_chunks = 0
        total_batches = 0

        upload_start = time.time()

        writer({
            "status": f"Preparing upload for {len(documents)} chunks"
        })

        futures = []

        # Use ThreadPoolExecutor for parallel uploads
        with ThreadPoolExecutor(max_workers=5) as executor:
            
            for batch_id, i in enumerate(range(0, len(documents), batch_size), start=1):
                batch = documents[i:i + batch_size]
                total_batches += 1

                writer({
                    "status": f"Submitting batch {batch_id}/{((len(documents)-1)//batch_size)+1}"
                })

                futures.append(
                    executor.submit(upload_batch_in_db, batch, batch_id)
                )

            completed_batches = 0

            # Wait for all batches to complete
            for future in as_completed(futures):
                uploaded_chunks += future.result()
                completed_batches += 1

                writer({
                    "status": f"Completed {completed_batches}/{total_batches} batches"
                })

        state["uploaded_chunks"] = uploaded_chunks
        state["total_batches"] = total_batches
        state["vector_upload_time"] = time.time() - upload_start
        state["embedding_status"] = "COMPLETED"

        writer({
            "status": f"Upload completed. {uploaded_chunks} chunks stored successfully"
        })

        logger.info(
            "Upload completed: %s chunks in %s batches",
            uploaded_chunks,
            total_batches
        )

        return state

    except Exception as e:
        state["embedding_status"] = "FAILED"
        logger.exception("Error during upload")
        writer({
            "status": f"Upload failed: {str(e)}"
        })
        raise


def upload_batch_in_db(batch: list[Document], batch_id: int):
    """Upload a single batch to the vector store"""
    
    try:
        logger.info("Uploading batch %s with %s chunks", batch_id, len(batch))
        
        vector_store.add_documents(batch)
        
        logger.info("Batch %s uploaded successfully", batch_id)
        
        return len(batch)

    except Exception:
        logger.exception("Failed to upload batch %s", batch_id)
        raise


def upload_workflow():
    """Create the upload workflow graph"""
    
    graph = StateGraph(UploadState)

    graph.add_node("load_file", load_file)
    graph.add_node("upload_batches", split_into_batches)

    graph.add_edge(START, "load_file")
    graph.add_edge("load_file", "upload_batches")
    graph.add_edge("upload_batches", END)

    return graph.compile()