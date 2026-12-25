# AstraHost

A mobile-first, self-hosted hosting control panel project.

## Current status

Phase 1 provides:
- Responsive dashboard in `public/index.html`
- FastAPI health endpoint
- In-memory demo server registry (not real VPS provisioning)
- GitHub Codespaces development configuration

## Run in GitHub Codespaces

1. Open this repository on GitHub.
2. Choose **Code → Codespaces → Create codespace on main**.
3. In the Codespaces terminal, run:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

4. Open the forwarded port 8000. The dashboard is served at `/` and API docs at `/docs`.

## Local development

Install dependencies with `pip install -r requirements.txt`, then run the command above.

## Roadmap

- Persistent database and authentication
- Isolated container provisioning on a connected Linux host
- Browser terminal with per-user isolation and resource limits
- Codespace-style workspace
- Multi-node scheduling and monitoring
- KVM/QEMU integration on compatible Linux hardware

## Important limits

This starter does not yet provision real servers or execute shell commands. GitHub Codespaces is a development environment, not an unlimited production hosting provider. Actual hosting capacity depends on connected hardware, compute, memory, storage, bandwidth, and provider quotas. Never expose an unrestricted root shell to public users.
