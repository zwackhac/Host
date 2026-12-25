# AstraHost

A mobile-first cloud hosting control panel under development.

## Current features

- Responsive server dashboard
- FastAPI health endpoint and demo server registry
- GitHub Codespaces devcontainer configuration
- Interactive browser terminal using xterm.js and a PTY
- Terminal authentication using an environment token

## Run in GitHub Codespaces

1. Open **Code → Codespaces** and create/open a Codespace for this repository.
2. In the Codespace terminal, pull the latest code:

```bash
git pull origin main
pip install -r requirements.txt
```

3. Stop an older Uvicorn process with Ctrl+C.
4. Generate a private terminal token and start the app:

```bash
export ASTRA_TERMINAL_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
echo "$ASTRA_TERMINAL_TOKEN"
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

5. Copy the printed token into the AstraTerminal token field on the dashboard and tap **Connect terminal**.
6. Keep the forwarded port **Private** in the Codespaces Ports tab. Do not share the token or expose this shell publicly.

The terminal runs as the current Codespace user, not root. It is a real interactive shell, so commands, interactive programs, and shell scripts run in that Codespace. Anyone who obtains the token can control that Codespace account; treat it like a password.

## Current limitations

The server cards are demo records stored in process memory. They do not create VPS instances or containers. Real hosting still requires compute hardware, persistent storage, networking, resource quotas, and a secure multi-user isolation layer. Do not use this development terminal as a public multi-user hosting service.
