from fastapi import APIRouter
from fastapi.websockets import WebSocket,WebSocketDisconnect
from src.utils import llm
from fastapi.responses import JSONResponse
import json

router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)

@router.websocket("/query")
async def chatbot_with_user(websocket: WebSocket):

    await websocket.accept()

    try:

        while True:

            # Receive user query
            query = await websocket.receive_text()

            print(query)

            user_message = json.loads(query)

            # LLM response
            response = llm.invoke(user_message.get("message"))

            # Send response
            await websocket.send_text(
                response.content
            )

    except WebSocketDisconnect:
        print("Client disconnected")

    except Exception as e:

        await websocket.send_text(
            f"Error : {str(e)}"
        )

        await websocket.close()