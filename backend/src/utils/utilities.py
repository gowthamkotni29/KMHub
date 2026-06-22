from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_huggingface.embeddings import HuggingFaceEmbeddings
import os
from langchain_qdrant import QdrantVectorStore 
from qdrant_client import QdrantClient
from qdrant_client.models import Distance,VectorParams

load_dotenv()

llm  = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model=os.getenv("GROQ_CHAT_MODEL"),
    temperature=0
)

embedding_model = HuggingFaceEmbeddings(
    model_name="BAAI/bge-large-en-v1.5",
    model_kwargs={
        "device": "cpu" 
    },
    encode_kwargs={
        "normalize_embeddings": True
    }
)

client = QdrantClient(
    url="http://localhost:6333"
)

COLLECTION_NAME = os.getenv("COLLECTION_NAME")

if not client.collection_exists(collection_name=COLLECTION_NAME):

    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(
            size=1024,
            distance=Distance.COSINE
        )
    )

vector_store = QdrantVectorStore(
    client= client,
    embedding=embedding_model,
    collection_name=COLLECTION_NAME
)

