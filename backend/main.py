from fastapi import FastAPI, UploadFile, File, WebSocket, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import shutil
import os
import uuid
import asyncio
import json
from typing import Dict

# Import the celery app and tasks
from backend.worker import process_file, celery_app
from celery.result import AsyncResult

app = FastAPI(title="SRNARC Agentic Backend")

# Create uploads directory
UPLOAD_DIR = "backend/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"status": "online", "system": "SRNARC Agentic Translator"}

def get_file_type(filename: str) -> str:
    ext = filename.split(".")[-1].lower()
    if ext in ["pdf", "docx", "pptx", "xlsx", "txt", "rtf"]:
        return "document"
    elif ext in ["mp4", "mkv", "mov", "mp3", "wav", "m4a"]:
        return "multimedia"
    elif ext in ["jpg", "png", "tiff", "cbz", "cbr"]:
        return "image"
    elif ext in ["html", "json", "xml", "po", "pot", "yaml", "resx", "strings"]:
        return "code"
    else:
        return "unknown"

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    # 1. Generate unique ID
    job_id = str(uuid.uuid4())
    safe_filename = f"{job_id}_{file.filename}" 
    file_path = os.path.join(UPLOAD_DIR, safe_filename)

    # 2. Save file to disk
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
         raise HTTPException(status_code=500, detail=f"File save failed: {e}")

    # 3. Determine agent type
    agent_type = get_file_type(file.filename)
    if agent_type == "unknown":
        os.remove(file_path) # Cleanup
        raise HTTPException(status_code=400, detail="Unsupported file format")

    # 4. Dispatch to Celery Worker
    # We pass job_id as the task_id to make lookup easier, or keep them separate.
    # Here we let Celery generate task_id, but we track job_id in args.
    task = process_file.apply_async(args=[file_path, agent_type, job_id], task_id=job_id)

    return {
        "job_id": job_id,
        "task_id": task.id,
        "status": "queued",
        "agent": agent_type,
        "filename": file.filename
    }

@app.websocket("/ws/{job_id}")
async def websocket_endpoint(websocket: WebSocket, job_id: str):
    await websocket.accept()
    await websocket.send_text(f"Connected. Monitoring Job {job_id}...")
    
    last_state = None
    last_meta_step = None

    try:
        while True:
            task_result = AsyncResult(job_id, app=celery_app)
            state = task_result.status
            info = task_result.info or {}
            
            # Extract 'step' from meta if available
            current_step = info.get('step', '') if isinstance(info, dict) else str(info)

            # Only send update if changed
            if state != last_state or current_step != last_meta_step:
                msg = f"Agent [{state}]: {current_step}"
                if state == "SUCCESS":
                    msg = f"DONE. Output: {info.get('output_file', 'unknown')}"
                elif state == "FAILURE":
                    msg = f"ERROR: {str(info)}"
                
                await websocket.send_text(msg)
                last_state = state
                last_meta_step = current_step
            
            if state in ["SUCCESS", "FAILURE", "REVOKED"]:
                break
                
            await asyncio.sleep(0.5) # Poll every 500ms
            
    except Exception as e:
        print(f"WebSocket Error: {e}")
    finally:
        try:
            await websocket.close()
        except:
            pass
    
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
