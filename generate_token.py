from pathlib import Path
import secrets
import os

token_path = Path(__file__).resolve().parent / "token.txt"
token = secrets.token_urlsafe(32)

fd = os.open(token_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
with os.fdopen(fd, "w", encoding="utf-8") as f:
    f.write(token + "\n")

print("AstraHost token saved to token.txt")
print("Keep this file private. It is excluded from Git.")
