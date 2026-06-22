from fastapi import FastAPI,Depends,HTTPException
from sqlalchemy.orm import Session
from fastapi.responses import JSONResponse,StreamingResponse
from fastapi import UploadFile
from src.utils import llm,vector_store,embedding_model
import logging
import os
from .chat_api import router,chatbot_with_user
from src.models import User,Document
from src.utils import Base,connection
from src.utils.database import get_db
from src.security.auth import router as auth_router
from fastapi.middleware.cors import CORSMiddleware
from src.flows.agentic_flow import agentic_workflow
from src.security.auth import get_current_user
from datetime import date

Base.metadata.create_all(bind = connection)

logging.basicConfig(
    level=logging.INFO,
    format=(
        "[%(asctime)s] "
        "[%(levelname)s] "
        "[%(module)s] "
        "%(message)s"
    ),
    datefmt="%Y-%m-%d %H:%M:%S"
)

logger = logging.getLogger(name="log")


app = FastAPI(description="Upload Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router=router)
app.include_router(router=auth_router)

from fastapi import FastAPI, Depends, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from datetime import date
import json
import os

from fastapi import FastAPI, Depends, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import date
import json
import os
import logging
import asyncio

from src.models import User, Document
from src.utils import Base, connection
from src.utils.database import get_db
from src.security.auth import router as auth_router, get_current_user
from .chat_api import router

Base.metadata.create_all(bind=connection)

logging.basicConfig(
    level=logging.INFO,
    format=(
        "[%(asctime)s] "
        "[%(levelname)s] "
        "[%(module)s] "
        "%(message)s"
    ),
    datefmt="%Y-%m-%d %H:%M:%S"
)

logger = logging.getLogger(name="log")

app = FastAPI(description="Upload Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router=router)
app.include_router(router=auth_router)


@app.get("/documents")
async def get_documents(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all documents for the current user"""
    
    try:
        documents = db.query(Document).filter(Document.user_id == current_user["id"]).all()
        return JSONResponse(content=[{
            "id": doc.doc_id,
            "title": doc.title,
            "filename": doc.filename,
            "type_extension": doc.type_extension,
            "upload_date": doc.upload_date.isoformat(),
            "file_size": doc.file_size
        } for doc in documents])
    
    except Exception as e:
        logger.exception("Error fetching documents")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

@app.post("/upload/file")
async def process_file(
    file: UploadFile,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Upload and process a document file"""
    
    try:
        # Save uploaded file
        upload_dir = "uploads"
        os.makedirs(upload_dir, exist_ok=True)

        upload_path = os.path.join(upload_dir, file.filename)

        with open(upload_path, "wb") as f:
            content = await file.read()
            f.write(content)

        # Save document metadata to database
        extension = file.filename.split(".")[-1]

        document = Document(
            user_id=current_user["id"],
            title=file.filename,
            filename=file.filename,
            type_extension=extension,
            upload_date=date.today(),
            file_size=str(len(content))
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        logger.info(f"File saved: {file.filename}")

        # Import here to avoid circular imports
        from src.flows.upload_flow import upload_workflow

        initial_state = {
            "file_path": upload_path,
            "file_name": file.filename,
            "file_size": len(content)
        }

        workflow = upload_workflow()

        async def event_generator():
            """Generate SSE events from workflow"""
            
            try:
                yield f"data:{json.dumps({'status': 'File uploaded successfully'})}\n\n"

                # Stream workflow events
                async for chunk in workflow.astream(
                    initial_state,
                    stream_mode="custom"
                ):
                    yield f"data:{json.dumps(chunk)}\n\n"
                    await asyncio.sleep(0)  # Allow other tasks to run

                yield f"data:{json.dumps({'status': 'Processing completed'})}\n\n"
                
            except Exception as e:
                logger.exception("Error in event generator")
                yield f"data:{json.dumps({'status': f'Error: {str(e)}'})}\n\n"

        return StreamingResponse(
            event_generator(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
                "Access-Control-Allow-Origin": "*",
            }
        )

    except Exception as e:
        logger.exception("Error processing file")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@app.get("/")
async def root():
    return {"message": "Upload API is running"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}