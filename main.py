import io
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from starlette.concurrency import run_in_threadpool
from pydantic import BaseModel, Field
from typing import Literal
from pypdf import PdfReader
from .config import get_settings
from .safety import NOTICE, URGENT, is_urgent
from .watsonx import answer

s = get_settings()
app = FastAPI(title="HealthAssist AI", version="0.1.0",
              description="Academic educational prototype; not for clinical decisions.")
app.add_middleware(CORSMiddleware, allow_origins=[s.frontend_origin, "http://localhost:5173"],
                   allow_credentials=False, allow_methods=["GET","POST"], allow_headers=["*"])

class Msg(BaseModel):
    role: Literal["user","assistant"]
    content: str = Field(min_length=1, max_length=8000)
class ChatIn(BaseModel):
    messages: list[Msg] = Field(min_length=1, max_length=16)
    agent: Literal["general","asthma","diabetes"] = "general"

@app.get("/api/health")
def health():
    return {"status":"ok","mode":"educational-prototype"}

@app.post("/api/chat")
async def chat(req: ChatIn):
    messages = [m.model_dump() for m in req.messages]
    if messages[-1]["role"] != "user":
        raise HTTPException(422, "Last message must be from the user.")
    if is_urgent(messages[-1]["content"]):
        return {"answer":URGENT, "agent":req.agent, "safety_notice":NOTICE}
    try:
        result = await run_in_threadpool(answer, messages, req.agent)
        return {"answer":result, "agent":req.agent, "safety_notice":NOTICE}
    except Exception:
        raise HTTPException(502, "AI service unavailable. Check server configuration.")

@app.post("/api/document-qa")
async def document_qa(file: UploadFile = File(...), question: str = Form(...)):
    if file.content_type != "application/pdf" or not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(415, "Please upload a PDF.")
    data = await file.read(s.max_upload_mb * 1024 * 1024 + 1)
    if len(data) > s.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, "PDF exceeds the 8 MB upload limit.")
    if not data.startswith(b"%PDF"):
        raise HTTPException(400, "Invalid PDF file.")
    try:
        reader = PdfReader(io.BytesIO(data), strict=True)
        text = "\\n".join((p.extract_text() or "") for p in reader.pages[:30])[:24000]
    except Exception:
        raise HTTPException(400, "Could not read PDF.")
    if not text.strip():
        raise HTTPException(422, "No selectable text found; scanned PDFs are not supported.")
    if is_urgent(question):
        return {"answer":URGENT, "filename":file.filename, "safety_notice":NOTICE}
    try:
        result = await run_in_threadpool(answer, [{"role":"user","content":question[:2000]}], "general", text)
        return {"answer":result, "filename":file.filename, "safety_notice":NOTICE}
    except Exception:
        raise HTTPException(502, "AI service unavailable. Check server configuration.")
