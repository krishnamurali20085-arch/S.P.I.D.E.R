# 🕷 S.P.I.D.E.R.
### Self-reliant Processing Intelligence with Distributed Execution and Reasoning

**Version:** 0.3.0 — Phase 3: Neural Development Lab  
**Platform:** Windows 10/11 | Python 3.10+  
**Hardware target:** 8 GB RAM, CPU-only, no GPU required  
**Licence:** MIT (all dependencies are free and open-source)

---

## Overview

S.P.I.D.E.R. is a modular, hybrid AI platform that runs entirely on your local machine.
It operates offline by default and gains additional capabilities when internet access is
available and explicitly enabled.

---

## Quick Start

### 1. Prerequisites

- Python 3.10 or later: https://www.python.org/downloads/
- Git (optional): https://git-scm.com/

Verify your Python version:
```powershell
python --version
```

### 2. Install dependencies

```powershell
cd "c:\PROJECT\S.P.I.D.E.R(Self-sustaining Personal Intelligence with Dynamic Execution and Retrieval)"
pip install -r requirements.txt
```

### 3. Run S.P.I.D.E.R.

```powershell
python main.py
```

### 4. Other launch options

```powershell
python main.py --version    # Print version
python main.py --status     # Print system status and exit
python main.py --test       # Run self-test suite and exit
```

---

## Optional: Enable conversational AI with Ollama

Phase 1 runs fully offline without any language model.  To enable natural
conversational responses, install Ollama and pull a lightweight model.

```powershell
# 1. Download and install Ollama for Windows
#    https://ollama.com/download/windows

# 2. Pull a model suitable for 8 GB RAM (choose one)
ollama pull tinyllama      # ~600 MB — fastest
ollama pull phi3:mini      # ~2.3 GB — better quality
ollama pull mistral        # ~4.1 GB — high quality

# 3. Start Ollama (it runs as a background service after install)
ollama serve

# 4. Launch S.P.I.D.E.R. — it will automatically detect Ollama
python main.py
```

Change the default model in `config.py`:
```python
OLLAMA_DEFAULT_MODEL = "phi3:mini"   # or whichever model you pulled
```

---

## CLI Commands

| Input | Action |
|-------|--------|
| Any text | Classified and processed by the intelligence engine |
| `/help` | Show all slash commands |
| `/status` | System health, mode, memory stats |
| `/mode standalone` | Switch to fully offline mode |
| `/mode network` | Enable internet access |
| `/mode hybrid` | Local + network, context-dependent |
| `/memory` | List all long-term memories |
| `/save <text>` | Save something to long-term memory |
| `/forget <id>` | Delete a memory by its numeric id |
| `/history` | View plan execution history |
| `/network` | Check internet connectivity |
| `/clear` | Clear the terminal screen |
| `/exit` | Shut down S.P.I.D.E.R. |

**Natural-language equivalents also work:**
- `remember that my name is Alex`
- `recall my memories`
- `calculate 15 * 7 + 3`
- `read file notes.txt`
- `switch to hybrid mode`

---

## Project Structure

```
S.P.I.D.E.R./
├── main.py                  Entry point
├── cli.py                   Interactive CLI interface
├── config.py                Central configuration
├── logger.py                Rotating file logger
├── requirements.txt         Python dependencies
│
├── intelligence/            Language understanding
│   ├── intent.py            Rule-based intent classifier
│   └── router.py            Command dispatcher + handlers
│
├── engines/                 Core processing engines
│   ├── standalone.py        Offline-first engine
│   ├── network.py           Optional network engine
│   └── reasoning.py         Task decomposition + planning
│
├── memory/                  Persistence layer
│   ├── short_term.py        In-session conversational memory (SQLite)
│   ├── long_term.py         User-approved persistent memory (SQLite)
│   └── memory_manager.py    Unified memory interface
│
├── neural_lab/              Experimental ML (Phase 3)
│   └── perceptron.py        Perceptron implementation (NumPy)
│
└── data/                    Runtime data (auto-created)
    ├── memory/              SQLite databases
    ├── logs/                Rotating log files
    ├── models/              Saved model weights
    └── exports/             Generated documents
```

---

## Development Roadmap

| Phase | Status | Description |
|-------|--------|-------------|
| **1 — Foundation** | ✅ Complete | Project structure, CLI, memory, intent, routing, reasoning |
| **2 — Intelligence** | ✅ Complete | Context manager, 20 intents, Ollama client, code/math/plan handlers, streaming |
| **3 — Neural Lab** | ✅ Complete | Activations, losses, layers, backprop, Adam/SGD, Trainer, 4 experiments |
| **4 — Hybrid Connectivity** | 🔜 Next | Web search, public APIs, offline fallback |
| **5 — Execution** | 🔜 Planned | File ops, code assistance, task automation |
| **6 — Voice & UI** | 🔜 Planned | Whisper STT, Piper TTS, desktop GUI |
| **7 — Advanced Intelligence** | 🔜 Planned | Transformers, fine-tuning, multimodal |

---

## Security & Privacy

- All data is stored locally in `data/` — nothing is sent anywhere without your permission.
- Network mode is **disabled by default**.
- File reading is restricted to safe extensions (see `SAFE_READ_EXTENSIONS` in `config.py`).
- Destructive shell commands are blocked (see `BLOCKED_COMMANDS` in `config.py`).
- API keys and credentials are never stored in code.

---

## Running the Neural Lab

```powershell
pip install numpy
python neural_lab/perceptron.py
```

This trains a perceptron on the AND gate and prints accuracy results.

---

## Logs

Rotating logs are written to `data/logs/spider.log`.
Set `LOG_LEVEL = "DEBUG"` in `config.py` for verbose output.

---

## Neural Development Lab (Phase 3)

The Neural Lab is a fully self-contained ML research environment built from scratch using **NumPy only** (no PyTorch, no TensorFlow).

### Enter the lab

```powershell
pip install numpy
python main.py --neural-lab
```

### Run experiments directly

```powershell
python main.py --run-experiment xor         # XOR classification
python main.py --run-experiment sine        # Sine curve regression
python main.py --run-experiment circles     # Concentric circles
python main.py --run-experiment multiclass  # 3-class softmax
python main.py --run-experiment all         # All four
python main.py --run-experiment all --quick # Fast mode
```

### What's implemented

| Module | Contents |
|--------|----------|
| `activations.py` | Linear, Sigmoid, Tanh, ReLU, LeakyReLU, ELU, Softmax |
| `losses.py` | MSE, MAE, Huber, Binary Cross-Entropy, Categorical Cross-Entropy |
| `layers.py` | Dense (fully-connected), Dropout |
| `network.py` | NeuralNetwork: forward, backward, predict, save, load, summary |
| `trainer.py` | Trainer with mini-batches, early stopping, LR decay; SGD+momentum; Adam |
| `data_utils.py` | train/val split, MinMaxScaler, StandardScaler, one-hot, batch generator, 4 synthetic datasets |
| `experiments.py` | 4 experiments: XOR, Sine, Circles, Multiclass |
| `perceptron.py` | Rosenblatt Perceptron (Phase 1 baseline) |
| `lab_cli.py` | Interactive lab REPL |

### Use from Python

```python
import numpy as np
from neural_lab import NeuralNetwork, Dense, Dropout, Trainer, Adam
from neural_lab import make_xor, train_val_split, MinMaxScaler

# Build a network
net = NeuralNetwork(loss="bce")
net.add(Dense(2, 16, activation="relu"))
net.add(Dense(16, 1, activation="sigmoid"))
print(net.summary())

# Prepare data
X, y = make_xor(n_samples=1000)
X_train, X_val, y_train, y_val = train_val_split(X, y)
scaler = MinMaxScaler().fit(X_train)
X_train, X_val = scaler.transform(X_train), scaler.transform(X_val)

# Train
trainer = Trainer(net, optimiser=Adam(lr=0.005), batch_size=32, verbose=50)
history = trainer.train(X_train, y_train, X_val, y_val, epochs=500)
trainer.plot_history()

# Save
net.save("data/models/neural/my_model.npz")
```

---

## Assistant behaviour spec

`MASTER_PROMPT.md` is the master system prompt for S.P.I.D.E.R. It defines the
identity, communication style, reasoning, honesty rules, memory and privacy
rules and operating principles. It is applied to:

- the web assistant in `worker/src/persona.ts` (every chat request)
- the Python CLI in `config.py` → `OLLAMA_SYSTEM_PROMPT`

## JARVIS Web Console (v0.5)

A web front end and cloud backend turn S.P.I.D.E.R. into a JARVIS-style assistant:
it talks with you by text or voice, remembers facts, manages tasks, runs
calculations, checks the weather and looks things up.

| Piece | Stack | Folder |
|-------|-------|--------|
| Web UI | Next.js 16 + React 19 + Tailwind CSS 4 | `web/` |
| Main backend | Cloudflare Worker (Hono) + Gemini API | `worker/` |
| Database + Auth | Supabase Postgres (RLS) + Supabase Auth | `supabase/` |
| Future specialists | Java 17 + Spring Boot (scaffold only) | `services/` |

The web UI has a clean, dark, ChatGPT-style layout: chat list on the left, a
centered conversation with a rounded composer, and a **Memory** button in the top
bar that opens memory, tasks and system status.

### How the JARVIS behaviour works

0. **Two brains: API and standalone** (`CHAT_MODE` in `worker/wrangler.jsonc`):
   `auto` uses Gemini when `GEMINI_API_KEY` is set and falls back to the built-in
   standalone brain when the key is missing or the API is busy. `api` uses Gemini
   only. `standalone` never calls an AI API: pattern matching in
   `worker/src/standalone.ts` handles remember, recall, forget, tasks, maths,
   weather, Wikipedia lookups and time. Both modes share the same chat history,
   memory and tasks in Supabase. The top bar shows `Standalone` when it is active.
1. **Persona instruction** (`worker/src/persona.ts`, built from
   `MASTER_PROMPT.md`): calm, brief, addresses you as "sir" (changeable), acts
   first and confirms after.
2. **Tools** (`worker/src/tools.ts`): Gemini function calling does real work —
   `remember_fact`, `recall_memory`, `forget_memory`, `create_task`, `list_tasks`,
   `complete_task`, `calculate`, `lookup`, `get_weather`.
3. **Memory** (Supabase): saved facts and open tasks are added to every request,
   so the assistant knows you better over time.
4. **Voice** (browser Web Speech API): tap the mic in the message box, speak, and
   hear the reply. The speaker and mic buttons in the top bar toggle spoken
   replies and hands-free mode.

### One-time setup

1. Apply the schema: run `supabase/migrations/0001_spider_jarvis.sql` in the
   Supabase SQL Editor, or `cd supabase && npm install && npm run migrate` with
   `DATABASE_URL` set to your Postgres connection string.
2. `worker/.dev.vars`: set `SUPABASE_PUBLISHABLE_KEY`. Set `GEMINI_API_KEY`
   (get a key at https://aistudio.google.com/apikey) for API mode. Leave it empty,
   or set `CHAT_MODE` to `standalone` in `worker/wrangler.jsonc`, to run without
   any AI API.
3. `web/.env.local`: set `NEXT_PUBLIC_SUPABASE_URL`,
   `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY` and `NEXT_PUBLIC_WORKER_URL`.
4. On the landing page, click "Sign up" to create an account (confirm the email
   Supabase sends), then log in.

### Run locally (two terminals)

```powershell
cd worker; npm install; npm run dev      # http://127.0.0.1:8787
cd web;    npm install; npm run dev      # http://127.0.0.1:3000
```

Deployment steps are in `worker/README.md`. Before going live, set
`ALLOWED_ORIGINS` on the Worker to your web origin, set `NEXT_PUBLIC_WORKER_URL`
in the web app to the deployed Worker URL, and optionally set `ALLOWED_EMAILS`
to keep the assistant to yourself.
