from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent.parent
app = FastAPI(title="AstraHost API", version="0.1.1")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict this to the dashboard origin before public deployment.
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["*"],
)

servers = {}

class ServerCreate(BaseModel):
    name: str = Field(min_length=1, max_length=40)
    template: str = Field(default="Ubuntu", max_length=30)

@app.get("/")
def dashboard():
    return FileResponse(ROOT / "public" / "index.html")

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "AstraHost API", "time": datetime.now(timezone.utc).isoformat()}

@app.get("/api/servers")
def list_servers():
    return list(servers.values())

@app.post("/api/servers", status_code=201)
def create_server(payload: ServerCreate):
    server_id = str(uuid4())[:8]
    server = {
        "id": server_id,
        "name": payload.name.strip(),
        "template": payload.template,
        "status": "provisioning-demo",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "note": "Demo record only; no VM or container has been started."
    }
    servers[server_id] = server
    return server

@app.delete("/api/servers/{server_id}", status_code=204)
def delete_server(server_id: str):
    if server_id not in servers:
        raise HTTPException(status_code=404, detail="Server not found")
    del servers[server_id]
    return None
