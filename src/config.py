"""Central configuration loaded from environment variables / .env file.

Never hard-code API keys here. Copy .env.example to .env and fill in values.
"""
import os
from pathlib import Path

try:
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
except ImportError:  # python-dotenv is optional
    pass

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"

# Which LLM backend to use:
#   "gemini"  -> Google Gemini API (free tier key from Google AI Studio)
#   "openai"  -> any OpenAI-compatible server: Ollama, llama.cpp server, Groq, OpenAI ...
#   "rule"    -> no LLM at all (offline rule-based parser; for development only)
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai").strip().lower()

# Gemini settings
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# OpenAI-compatible settings (defaults point to a local Ollama server)
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "not-needed-for-local")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "qwen2.5:3b")

# Prompt version used by the extractor: "v1" (initial) or "v2" (improved)
PROMPT_VERSION = os.getenv("PROMPT_VERSION", "v2").strip().lower()

LLM_TIMEOUT_SECONDS = float(os.getenv("LLM_TIMEOUT_SECONDS", "60"))
DEFAULT_CURRENCY = os.getenv("DEFAULT_CURRENCY", "SAR")

# Input validation limits
MAX_MESSAGE_CHARS = 600
MAX_AMOUNT = 10_000_000  # anything above this is treated as invalid input
MAX_GOAL_MONTHS = 120
