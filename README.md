# AstraHost

A mobile-first cloud hosting control panel under development.

## Run in GitHub Codespaces

1. Open this repository in GitHub Codespaces.
2. Pull and install dependencies:

```bash
git pull origin main
pip install -r requirements.txt
```

3. Stop an older Uvicorn process with Ctrl+C.
4. Generate a private token file:

```bash
python generate_token.py
```

This creates `token.txt` in the repository workspace with owner-only file permissions. The file is listed in `.gitignore` and must never be committed or shared.

5. Load the token into the server environment and start AstraHost:

```bash
export ASTRA_TERMINAL_TOKEN="$(cat token.txt)"
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

6. Open the forwarded port dashboard, paste the contents of `token.txt` into the terminal token field, and tap **Connect terminal**.

To copy the token from the Codespace terminal, run:

```bash
cat token.txt
```

Keep the forwarded port **Private** in the Codespaces Ports tab. Anyone with the token can control the Codespace account through the terminal. Regenerate it if exposed by running `python generate_token.py`, then restart the server so it loads the new value.

## Current limitations

The server cards are demo records stored in process memory. They do not create VPS instances or containers. Real hosting requires compute hardware, persistent storage, networking, resource quotas, and a secure multi-user isolation layer. Do not expose this development shell as a public multi-user hosting service.
