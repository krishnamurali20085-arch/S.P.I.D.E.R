"""
S.P.I.D.E.R. cli.py — Command-line interface (Phase 2).

Phase 2 upgrades
────────────────
  - Streaming output: LLM tokens printed as they arrive
  - /models  — list and switch Ollama models
  - /session — show current session info and context summary
  - /think   — multi-step reasoning mode (uses ReasoningEngine)
  - /debug   — toggle debug info display (intent + confidence)
  - Ambiguous intent hint shown when classifier confidence is low
  - Version updated to 0.2.0 in banner

Slash commands
──────────────────────────────────────────────────────────────
  /help           Show CLI help
  /status         System status
  /mode <name>    Switch operating mode
  /memory         List long-term memories
  /forget <id>    Delete a long-term memory
  /save <text>    Save text to long-term memory
  /search <text>  Search long-term memories
  /models         List/switch Ollama models
  /session        Show current session and context summary
  /think <goal>   Run reasoning engine on a multi-step goal
  /history        Show plan execution history
  /debug          Toggle intent debug overlay
  /network        Check internet connectivity
  /clear          Clear terminal
  /exit           Shut down
"""

import sys
import os
import shutil

_ROOT = os.path.dirname(os.path.abspath(__file__))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from engines.network   import NetworkEngine
from engines.reasoning import ReasoningEngine
from config import VERSION, PROJECT_NAME, SEPARATOR, PROMPT_SYMBOL, SPIDER_SYMBOL


# ── ANSI colour helpers ────────────────────────────────────────────────────────

def _c(code: str, text: str) -> str:
    if not sys.stdout.isatty():
        return text
    return f"\033[{code}m{text}\033[0m"

RED     = lambda t: _c("31", t)
GREEN   = lambda t: _c("32", t)
YELLOW  = lambda t: _c("33", t)
CYAN    = lambda t: _c("36", t)
BOLD    = lambda t: _c("1",  t)
DIM     = lambda t: _c("2",  t)
MAGENTA = lambda t: _c("35", t)
BLUE    = lambda t: _c("34", t)
WHITE   = lambda t: _c("97", t)


# ── Banner ────────────────────────────────────────────────────────────────────

def _banner(ollama_ok: bool) -> None:
    width  = min(shutil.get_terminal_size().columns, 72)
    sep    = "─" * width
    ollama_badge = GREEN("● Ollama ready") if ollama_ok else YELLOW("○ Ollama offline")
    print()
    print(CYAN(sep))
    print(BOLD(CYAN(f"  🕷  {PROJECT_NAME} v{VERSION}")))
    print(CYAN("  Self-reliant Processing Intelligence with Distributed Execution and Reasoning"))
    print(DIM(CYAN(f"  Phase 2 — Intelligence  |  Offline-first  |  {ollama_badge}")))
    print(CYAN(sep))
    print()
    print(DIM("  Type a message or /help  |  Ctrl+C to quit"))
    print()


def _prompt(mode: str) -> str:
    colours = {"standalone": YELLOW, "network": GREEN, "hybrid": CYAN}
    col     = colours.get(mode, YELLOW)
    return f"{col(f'[{mode.upper()}]')} {BOLD(PROMPT_SYMBOL + ' ')} "


def _print_response(response: str) -> None:
    print()
    print(DIM(SEPARATOR))
    print(MAGENTA(f"  {SPIDER_SYMBOL}  S.P.I.D.E.R."))
    print()
    for line in response.splitlines():
        print(f"  {line}")
    print()
    print(DIM(SEPARATOR))
    print()


def _print_stream_header() -> None:
    print()
    print(DIM(SEPARATOR))
    print(MAGENTA(f"  {SPIDER_SYMBOL}  S.P.I.D.E.R."))
    print()
    print("  ", end="", flush=True)


def _print_stream_footer() -> None:
    print()
    print()
    print(DIM(SEPARATOR))
    print()


# ── CLI ───────────────────────────────────────────────────────────────────────

class CLI:

    def __init__(self):
        self.engine    = NetworkEngine()
        self.reasoning = ReasoningEngine(process_fn=self.engine.process)
        self._debug    = False    # show intent/confidence overlay

    # ── Slash command dispatcher ───────────────────────────────────────────────

    def _handle_slash(self, cmd: str) -> str | None:
        parts = cmd.split(maxsplit=1)
        verb  = parts[0].lower()
        arg   = parts[1].strip() if len(parts) > 1 else ""

        if verb == "/help":
            return self._help_text()

        if verb == "/status":
            return self.engine.process("status")

        if verb == "/mode":
            if not arg:
                return "Usage: /mode <standalone|network|hybrid>"
            return self.engine.process(f"switch to {arg}")

        if verb == "/memory":
            return self.engine.process("recall memories")

        if verb == "/forget":
            if not arg:
                return "Usage: /forget <id>"
            return self.engine.process(f"forget memory {arg}")

        if verb == "/save":
            if not arg:
                return "Usage: /save <text>"
            return self.engine.process(f"remember that {arg}")

        if verb == "/search":
            if not arg:
                return "Usage: /search <query>"
            return self.engine.process(f"search memories for {arg}")

        if verb == "/models":
            if arg:
                # Switch to specified model
                return self.engine.set_model(arg)
            # List models
            return self.engine.ollama_status()

        if verb == "/session":
            cs = self.engine.context_summary()
            mm = self.engine.memory.memory_summary()
            lines = [
                BOLD(CYAN("Session & Context")),
                f"  Session ID  : {mm['session_id'][:8]}…",
                f"  Turn count  : {cs['turn_count']}",
                f"  Topic       : {cs['current_topic']}",
                f"  Topic hist  : {' → '.join(cs['topic_history'][-3:]) or '—'}",
                f"  Last subject: {cs.get('last_subject') or '—'}",
                f"  STM window  : {mm['stm_messages']} messages",
                f"  LTM entries : {mm['total_approved']}",
                f"  Entities    : {sum(cs['entity_counts'].values())} tracked",
            ]
            prefs = cs.get("preferences", {})
            if prefs:
                lines.append(f"  Preferences : {', '.join(prefs.values())}")
            return "\n".join(lines)

        if verb == "/think":
            if not arg:
                return "Usage: /think <multi-step goal>"
            print()
            print(DIM(f"  Running reasoning engine on: {arg}"))
            print()
            result = self.reasoning.run(arg)
            return result

        if verb == "/history":
            history = self.reasoning.plan_history()
            if not history:
                return "No plan history yet."
            return "📋 Plan history:\n" + "\n".join(f"  {h}" for h in history)

        if verb == "/network":
            return self.engine.network_status()

        if verb == "/debug":
            self._debug = not self._debug
            state = "ON" if self._debug else "OFF"
            return f"Debug overlay: {state}"

        if verb == "/clear":
            os.system("cls" if os.name == "nt" else "clear")
            return None

        if verb in ("/exit", "/quit"):
            raise SystemExit(0)

        return f"Unknown command: {verb}  — try /help"

    @staticmethod
    def _help_text() -> str:
        return (
            BOLD(CYAN("S.P.I.D.E.R. CLI — Commands")) + "\n"
            + SEPARATOR + "\n"
            "  /help             — This help message\n"
            "  /status           — Full system status\n"
            "  /mode <name>      — standalone | network | hybrid\n"
            "  /models           — List installed Ollama models\n"
            "  /models <name>    — Switch active model\n"
            "  /memory           — List all long-term memories\n"
            "  /save <text>      — Save to long-term memory\n"
            "  /forget <id>      — Delete memory by id\n"
            "  /search <query>   — Search long-term memories\n"
            "  /session          — Current session and context info\n"
            "  /think <goal>     — Multi-step reasoning on a goal\n"
            "  /history          — Plan execution history\n"
            "  /network          — Internet connectivity check\n"
            "  /debug            — Toggle intent debug overlay\n"
            "  /clear            — Clear terminal\n"
            "  /exit             — Shut down\n"
            + SEPARATOR + "\n"
            "Natural language (no / prefix):\n"
            "  'remember that my name is Alex'\n"
            "  'write a Python function to reverse a string'\n"
            "  'explain what a decorator is'\n"
            "  'calculate sqrt(256) + 5^3'\n"
            "  'compare Python and JavaScript'\n"
            "  'plan how to build a REST API'\n"
            "  'read file notes.txt'\n"
            "  'switch to network mode'\n"
        )

    # ── Main REPL ─────────────────────────────────────────────────────────────

    def run(self) -> None:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        _banner(ollama_ok=self.engine.ollama.is_available())

        # Decide whether to stream based on Ollama availability
        use_stream = self.engine.ollama.is_available()

        while self.engine.is_running():
            try:
                mode       = self.engine.current_mode
                user_input = input(_prompt(mode))
            except (EOFError, KeyboardInterrupt):
                print()
                print(YELLOW("\nInterrupted. Shutting down S.P.I.D.E.R.…"))
                break

            user_input = user_input.strip()
            if not user_input:
                continue

            # ── Slash commands ────────────────────────────────────────────────
            if user_input.startswith("/"):
                try:
                    result = self._handle_slash(user_input)
                except SystemExit:
                    break
                if result is not None:
                    print()
                    # Print with indentation
                    for line in str(result).splitlines():
                        print(f"  {line}")
                    print()
                continue

            # ── Debug overlay ─────────────────────────────────────────────────
            if self._debug:
                from intelligence.intent import IntentClassifier
                clf      = IntentClassifier()
                hint     = self.engine.context.get_context_hint()
                dbg_res  = clf.classify(user_input, context_hint=hint)
                print(
                    DIM(
                        f"  [debug] intent={dbg_res.intent} "
                        f"conf={dbg_res.confidence:.2f}"
                        + (f" alt={dbg_res.alternative}" if dbg_res.alternative else "")
                    )
                )

            # ── Determine whether to stream ───────────────────────────────────
            # Quick check: re-classify to decide (classifier is cheap)
            from intelligence.intent import IntentClassifier as _IC
            _hint    = self.engine.context.get_context_hint()
            _iresult = _IC().classify(user_input, context_hint=_hint)
            _STREAMABLE = {
                "chat", "code_explain", "code_write", "debug_help",
                "summarise", "compare", "task_plan",
            }
            should_stream = use_stream and (_iresult.intent in _STREAMABLE)

            if should_stream:
                _print_stream_header()
                try:
                    for token, done in self.engine.process_stream(user_input):
                        if not done and token:
                            # Indent continuation lines
                            printed = token.replace("\n", "\n  ")
                            print(printed, end="", flush=True)
                        if done:
                            break
                except Exception as exc:
                    print(f"\n  ⚠ Streaming error: {exc}")
                _print_stream_footer()
            else:
                response = self.engine.process(user_input)
                _print_response(response)

            if not self.engine.is_running():
                break

        self.engine.shutdown()
        print(CYAN(f"\n  🕷  {PROJECT_NAME} session ended. Goodbye.\n"))


def main() -> None:
    CLI().run()


if __name__ == "__main__":
    main()
