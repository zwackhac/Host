import asyncio
import fcntl
import json
import os
import pty
import secrets
import signal
import struct
import termios
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent.parent
app = FastAPI(title="AstraHost API", version="0.3.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict this before public deployment.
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
    return FileResponse(ROOT / "public" / "index.html", headers={"Cache-Control": "no-store"})

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "AstraHost API", "version": "0.3.0", "time": datetime.now(timezone.utc).isoformat()}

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

@app.websocket("/ws/terminal")
async def terminal_socket(websocket: WebSocket):
    await websocket.accept()
    token = os.environ.get("ASTRA_TERMINAL_TOKEN", "")
    if not token:
        await websocket.send_text("\r\nAstraTerminal is locked: ASTRA_TERMINAL_TOKEN is not configured.\r\n")
        await websocket.close(code=1011)
        return

    try:
        auth_message = await asyncio.wait_for(websocket.receive_text(), timeout=15)
        supplied = json.loads(auth_message).get("token", "")
        if not isinstance(supplied, str) or not secrets.compare_digest(supplied, token):
            await websocket.send_text("\r\nAuthentication failed. Check your terminal token.\r\n")
            await websocket.close(code=1008)
            return
    except (asyncio.TimeoutError, json.JSONDecodeError, WebSocketDisconnect):
        await websocket.close(code=1008)
        return

    pid = None
    master_fd = None
    loop = asyncio.get_running_loop()
    try:
        pid, master_fd = pty.fork()
        if pid == 0:
            os.chdir(ROOT)
            shell = os.environ.get("SHELL", "/bin/bash")
            os.execvpe(shell, [shell, "-l", "-i"], os.environ.copy())

        os.set_blocking(master_fd, False)
        os.write(master_fd, b"clear\n")
        await websocket.send_text("Connected to the Codespace shell as the current Codespace user.\r\n")
        while True:
            output_ready = loop.create_future()

            def on_readable():
                if not output_ready.done():
                    try:
                        output_ready.set_result(os.read(master_fd, 65536))
                    except BlockingIOError:
                        return
                    except OSError:
                        output_ready.set_result(b"")

            loop.add_reader(master_fd, on_readable)
            input_task = asyncio.create_task(websocket.receive_text())
            try:
                done, pending = await asyncio.wait(
                    [input_task, output_ready], return_when=asyncio.FIRST_COMPLETED
                )
                if output_ready in done:
                    data = output_ready.result()
                    if data:
                        await websocket.send_text(data.decode("utf-8", errors="replace"))
                    else:
                        if not input_task.done():
                            input_task.cancel()
                        break
                if input_task in done:
                    message = input_task.result()
                    if message.startswith("{"):
                        try:
                            control = json.loads(message)
                        except json.JSONDecodeError:
                            control = {}
                        if control.get("type") == "resize":
                            cols = max(20, min(int(control.get("cols", 80)), 300))
                            rows = max(5, min(int(control.get("rows", 24)), 100))
                            fcntl.ioctl(master_fd, termios.TIOCSWINSZ, struct.pack("HHHH", rows, cols, 0, 0))
                            os.kill(pid, signal.SIGWINCH)
                        else:
                            os.write(master_fd, message.encode("utf-8"))
                    else:
                        os.write(master_fd, message.encode("utf-8"))
                for task in pending:
                    if task is not output_ready:
                        task.cancel()
            finally:
                loop.remove_reader(master_fd)
                if not input_task.done():
                    input_task.cancel()
    except (WebSocketDisconnect, asyncio.CancelledError):
        pass
    except (OSError, ProcessLookupError) as exc:
        try:
            await websocket.send_text(f"\r\nTerminal stopped: {exc}\r\n")
        except Exception:
            pass
    finally:
        if master_fd is not None:
            try:
                loop.remove_reader(master_fd)
            except Exception:
                pass
            try:
                os.close(master_fd)
            except OSError:
                pass
        if pid is not None:
            try:
                os.killpg(pid, signal.SIGHUP)
            except ProcessLookupError:
                pass
            try:
                os.waitpid(pid, os.WNOHANG)
            except ChildProcessError:
                pass
