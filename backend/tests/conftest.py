import os

from cryptography.fernet import Fernet

# Tests must pass with no network, no key and no developer .env. Set before any app import.
os.environ["ARENA_ENV"] = "development"
os.environ["ARENA_SESSION_KEY"] = Fernet.generate_key().decode()
os.environ["LLM_PROVIDER"] = "replay"
for name in ("GEMINI_API_KEY", "GEMINI_CORE_MODEL", "GEMINI_JUDGE_MODEL", "OLLAMA_MODEL"):
    os.environ.pop(name, None)
