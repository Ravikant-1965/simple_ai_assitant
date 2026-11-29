from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

# --- [PREVIOUS: Synchronous / Static JSON response] ---
# from simple_ai_assistant import get_ai_response

# --- [NEW: Generator for real-time token streaming] ---
from simple_ai_assistant import generate_chat_stream, new_chat, get_messages_for_api, get_current_chat_path
from memory import list_chats, load_chat, delete_chat

app = FastAPI()

# Allow React (running on localhost:5173 or fallback ports) to call this backend
app.add_middleware(
    CORSMiddleware,
    # --- [PREVIOUS: Fixed list of origins] ---
    # allow_origins=[
    #     "http://localhost:5173",
    #     "http://localhost:5174",
    #     "http://127.0.0.1:5173",
    #     "http://127.0.0.1:5174",
    # ],
    # --- [NEW: Allow any local frontend origin so no port is ever blocked by CORS] ---
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class MessageRequest(BaseModel):
    message: str

class ResumeRequest(BaseModel):
    path: str   # full file path of the chat to resume

class DeleteRequest(BaseModel):
    path: str   # full file path of the chat to delete

# --- [PREVIOUS: Static JSON endpoint that returned all text in one shot] ---
# @app.post("/api/chat")
# def chat_endpoint(req: MessageRequest):
#     reply = get_ai_response(req.message)
#     return {"reply": reply}

# --- [NEW: StreamingResponse endpoint yielding live tokens to React] ---
@app.post("/api/chat")
def chat_endpoint(req: MessageRequest):
    return StreamingResponse(
        generate_chat_stream(req.message),
        media_type="text/plain"
    )

# --- [NEW: Return list of saved chats for the sidebar] ---
@app.get("/api/chats")
def chats_endpoint():
    return list_chats()

# --- [NEW: Start a fresh chat session] ---
@app.post("/api/new-chat")
def new_chat_endpoint():
    new_chat()
    return {"status": "ok"}

# --- [NEW: Resume a past chat by its file path] ---
@app.post("/api/resume-chat")
def resume_chat_endpoint(req: ResumeRequest):
    data = load_chat(req.path)
    if data is None:
        return {"status": "error", "messages": []}
    # Load messages into the active session
    from simple_ai_assistant import resume_chat
    resume_chat(req.path, data["messages"])
    # Return only user/assistant messages for the frontend to render
    visible = [m for m in data["messages"] if m["role"] in ("user", "assistant")]
    return {"status": "ok", "title": data.get("title", ""), "messages": visible}

# --- [NEW: Delete a saved chat] ---
@app.post("/api/delete-chat")
def delete_chat_endpoint(req: DeleteRequest):
    if get_current_chat_path() == req.path:
        new_chat()
    success = delete_chat(req.path)
    return {"status": "ok" if success else "error"}
