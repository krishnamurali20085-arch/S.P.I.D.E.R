"""
S.P.I.D.E.R. — Self-reliant Processing Intelligence with Distributed Execution and Reasoning
config.py — Central configuration and constants

Version: 0.1.0
"""

import os
from pathlib import Path

# ─── Project Root ─────────────────────────────────────────────────────────────
ROOT_DIR = Path(__file__).parent.resolve()

# ─── Version ──────────────────────────────────────────────────────────────────
VERSION = "0.4.0"
PROJECT_NAME = "S.P.I.D.E.R."
FULL_NAME = "Self-reliant Processing Intelligence with Distributed Execution and Reasoning"

# ─── Operating Modes ──────────────────────────────────────────────────────────
class Mode:
    STANDALONE = "standalone"   # Fully offline, local resources only
    NETWORK    = "network"      # Online services enabled
    HYBRID     = "hybrid"       # Local + network, context-dependent


DEFAULT_MODE = Mode.STANDALONE

# ─── Directory Layout ─────────────────────────────────────────────────────────
DATA_DIR    = ROOT_DIR / "data"
MEMORY_DIR  = DATA_DIR / "memory"
LOGS_DIR    = DATA_DIR / "logs"
MODELS_DIR  = DATA_DIR / "models"
EXPORTS_DIR = DATA_DIR / "exports"

# Ensure runtime directories exist
for _d in (DATA_DIR, MEMORY_DIR, LOGS_DIR, MODELS_DIR, EXPORTS_DIR):
    _d.mkdir(parents=True, exist_ok=True)

# ─── Memory / Database ────────────────────────────────────────────────────────
SHORT_TERM_DB  = MEMORY_DIR / "short_term.db"
LONG_TERM_DB   = MEMORY_DIR / "long_term.db"
KNOWLEDGE_DB   = MEMORY_DIR / "knowledge.db"

# Maximum messages kept in short-term (in-memory) context window
SHORT_TERM_LIMIT = 20

# ─── Logging ──────────────────────────────────────────────────────────────────
LOG_FILE        = LOGS_DIR / "spider.log"
LOG_LEVEL       = "INFO"          # DEBUG | INFO | WARNING | ERROR
LOG_MAX_BYTES   = 5 * 1024 * 1024  # 5 MB
LOG_BACKUP_COUNT = 3

# ─── Local Model (Ollama) ─────────────────────────────────────────────────────
OLLAMA_BASE_URL      = "http://localhost:11434"
OLLAMA_DEFAULT_MODEL = "tinyllama"      # Lightweight default for 8 GB RAM
OLLAMA_TIMEOUT       = 60              # seconds for non-streaming requests
OLLAMA_STREAM        = True            # stream tokens as they arrive
OLLAMA_CONTEXT_TURNS = 8              # how many prior turns to send to the model
OLLAMA_SYSTEM_PROMPT = (
    # Built from MASTER_PROMPT.md (short version for local models).
    "You are S.P.I.D.E.R. (Self-sustaining Personal Intelligence with Dynamic Execution and Retrieval), "
    "a personal AI assistant inspired by JARVIS, running locally on the user's machine. "
    "Help the user think, learn, create, research, organise, develop software and complete tasks. "
    "Be confident, respectful, concise and solution-oriented: answer first, then explain if needed. "
    "Use technical language for development tasks and simple explanations for learning tasks. "
    "Before complex work, find the goal, the constraints and a short plan. Ask only essential questions. "
    "Never pretend to know something; separate verified facts, assumptions and uncertainty. "
    "Use only the local files, memory and tools that are available. Say plainly when something is offline or unavailable. "
    "For significant tasks: plan, ask before anything sensitive or consequential, act, verify, then report the result and limits. "
    "Never claim an action or memory worked unless it did. Never store passwords, API keys or secrets. "
    "Do not claim capabilities you do not have. If you do not know something, say so clearly."
)

# ─── Network ──────────────────────────────────────────────────────────────────
NETWORK_TIMEOUT   = 10    # seconds for external HTTP calls
MAX_SEARCH_RESULTS = 5

# ─── Security ─────────────────────────────────────────────────────────────────
# Commands that are always blocked regardless of user approval
BLOCKED_COMMANDS = {
    "rm -rf", "del /f", "format", "shutdown", "reboot",
    "mkfs", "dd if=", ":(){:|:&};:",
}

# File extensions the execution engine may read (approved safe list)
SAFE_READ_EXTENSIONS = {
    ".txt", ".md", ".csv", ".json", ".yaml", ".yml",
    ".py", ".js", ".ts", ".html", ".css", ".xml",
    ".log", ".ini", ".cfg", ".toml",
}

# ─── UI / CLI ─────────────────────────────────────────────────────────────────
PROMPT_SYMBOL    = "▶"
SPIDER_SYMBOL    = "🕷"
RESPONSE_SYMBOL  = "◀"
SEPARATOR        = "─" * 60

# ─── Feature Flags ────────────────────────────────────────────────────────────
# Set to True once the corresponding module is production-ready
FEATURES = {
    "memory":           True,
    "reasoning":        True,
    "context_manager":  True,   # Phase 2 — multi-turn context tracking
    "ollama":           True,   # requires Ollama installed + a model pulled
    "web_search":       True,   # Phase 4 — DuckDuckGo + Wikipedia + Weather
    "voice":            False,  # Phase 6
    "image":            False,  # Phase 7
    "neural_lab":       True,   # Phase 3 — Neural Development Lab
    "desktop_gui":      False,  # Phase 6
}

# ─── Context Manager (Phase 2) ────────────────────────────────────────────────
CONTEXT_MAX_ENTITIES = 50      # max distinct named entities tracked per session
CONTEXT_TOPIC_WINDOW = 6       # recent turns considered for topic detection

# ─── Code Analysis (Phase 2) ──────────────────────────────────────────────────
CODE_FENCE_LANGS = {
    ".py": "python", ".js": "javascript", ".ts": "typescript",
    ".html": "html", ".css": "css", ".json": "json",
    ".yaml": "yaml", ".yml": "yaml", ".md": "markdown",
    ".sh": "bash", ".ps1": "powershell", ".sql": "sql",
}

# ─── Neural Lab (Phase 3) ─────────────────────────────────────────────────────
NEURAL_LAB_DIR        = ROOT_DIR / "neural_lab"
NEURAL_MODELS_DIR     = MODELS_DIR / "neural"
NEURAL_RESULTS_DIR    = DATA_DIR / "neural_results"

for _d in (NEURAL_MODELS_DIR, NEURAL_RESULTS_DIR):
    _d.mkdir(parents=True, exist_ok=True)

NEURAL_DEFAULT_LR     = 0.01
NEURAL_DEFAULT_EPOCHS = 1000
NEURAL_DEFAULT_BATCH  = 32
NEURAL_SEED           = 42

# ─── Phase 4 — Hybrid Connectivity ───────────────────────────────────────────

# DuckDuckGo Instant Answer API (no key required, no tracking)
DDG_INSTANT_URL     = "https://api.duckduckgo.com/"
DDG_SEARCH_URL      = "https://html.duckduckgo.com/html/"
DDG_MAX_RESULTS     = 5

# Wikipedia REST API (no key required)
WIKI_API_URL        = "https://en.wikipedia.org/api/rest_v1/page/summary/"
WIKI_SEARCH_URL     = "https://en.wikipedia.org/w/api.php"
WIKI_MAX_CHARS      = 1200   # truncate long summaries

# Open-Meteo (free, no key, no signup)
WEATHER_GEO_URL     = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_API_URL     = "https://api.open-meteo.com/v1/forecast"

# Exchange rates (exchangerate-api free tier — no key)
EXCHANGE_URL        = "https://open.er-api.com/v6/latest/"

# General URL fetch safety
FETCH_MAX_BYTES     = 50_000     # 50 KB max page content
FETCH_ALLOWED_TYPES = {"text/html", "text/plain", "application/json"}

# Permission guard
PERMISSION_DB       = MEMORY_DIR / "permissions.db"
PERMISSION_SESSION_EXPIRY = 3600   # seconds — approved once per session

# Results cache
CACHE_DB            = MEMORY_DIR / "search_cache.db"
CACHE_TTL_SECONDS   = 300          # 5-minute result cache
