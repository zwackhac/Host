from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
import subprocess

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent.parent
app = FastAPI(title="AstraHost API", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict this before public deployment.
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["*"],
)

servers = {}

# Deliberately allowlisted: no arbitrary shell input or user-supplied arguments.
TERMINAL_COMMANDS = {
    "help": ["help"],
    "pwd": ["pwd"],
    "ls": ["ls", "-la"],
    "whoami": ["whoami"],
    "python --version": ["python", "--version"],
    "pip --version": ["pip", "--version"],
    "git status": ["git", "status", "--short", "--branch"],
    "uname -a": ["uname", "-a"],
}

class ServerCreate(BaseModel):
    name: str = Field(min_length=1, max_length=40)
    template: str = Field(default="Ubuntu", max_length=30)

class TerminalRequest(BaseModel):
    command: str = Field(min_length=1, max_length=40)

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

@app.get("/api/terminal/commands")
def terminal_commands():
    return {"commands": list(TERMINAL_COMMANDS.keys())}

@app.post("/api/terminal")
def terminal(payload: TerminalRequest):
    command = payload.command.strip()
    if command not in TERMINAL_COMMANDS:
        raise HTTPException(status_code=400, detail="Command not allowed. Type help to see available commands.")
    if command == "help":
        return {"command": command, "output": "Available commands:\n" + "\n".join(TERMINAL_COMMANDS.keys()), "exit_code": 0}
    try:
        result = subprocess.run(
            TERMINAL_COMMANDS[command],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
            shell=False,
        )
        output = (result.stdout + result.stderr).strip() or "(no output)"
        return {"command": command, "output": output[:6000], "exit_code": result.returncode}
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=408, detail="Command timed out.")
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="This command is unavailable in the Codespace.")
