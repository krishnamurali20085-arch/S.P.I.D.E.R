# Local AI Runtime Design

## Summary

S.P.I.D.E.R. will replace its Ollama-specific AI integration with an internal
local AI runtime. The runtime will expose one stable chat interface to CLI,
network engines, memory, and future UI clients while supporting two model
backends:

1. A tiny custom transformer trained incrementally by S.P.I.D.E.R.
2. A license-compatible open-model backend for useful general chat.

The first sub-project is the runtime and backend adapter boundary. It also
implements a minimal custom experimental model and training pipeline. It does
not claim to produce a capable general assistant before measured training and
evaluation.

The target environment is Windows 10/11, Python 3.10+, CPU-only training and
inference, and the existing offline-first architecture. Ollama will not be a
runtime dependency.

## Goals

- Remove Ollama HTTP, discovery, and model-management dependencies.
- Provide chat and streaming interfaces that are independent of model storage.
- Support a small custom transformer that can grow with added data and compute.
- Support an open local checkpoint fallback without changing router or CLI code.
- Keep all inference local by default.
- Preserve memory, context, intent routing, network mode, and permission behavior.
- Add measurable quality and resource checks before a backend becomes active.

## Non-goals

- Training a production-scale or generally competitive model from scratch.
- Claiming that the first custom model has conversational intelligence.
- Adding cloud inference as the default.
- Replacing the existing Neural Lab implementation.
- Implementing voice, image generation, or desktop UI in this sub-project.

## Recommended Architecture

The system will use an adapter-based runtime:

```text
CLI / future UI
      |
      v
Intent router + context manager + memory
      |
      v
LocalAIClient
      |
      +--> CustomTransformerBackend
      |
      +--> OpenCheckpointBackend
```

The runtime owns backend selection, fallback, context-window assembly, model
loading, generation, and status reporting. Individual backends own tokenization
and model execution only.

The custom backend is the experimental default during development. The open
checkpoint backend becomes the user-facing fallback as soon as a supported
checkpoint is downloaded and passes startup checks.

## Components

### LocalAIClient

`LocalAIClient` replaces `engines/ollama_client.py`.

It provides:

- `is_available(force_check=False) -> bool`
- `chat(...) -> str`
- `chat_stream(...) -> Generator[str, None, None]`
- `list_models() -> list[str]`
- `set_model(model_name) -> str`
- `status() -> dict`

It accepts assembled chat messages, conversation history, a system prompt, and
context hints. It does not know about Ollama URLs or response formats.

### AIBackend

`AIBackend` is the internal adapter interface:

- `name`
- `load()`
- `is_available()`
- `generate(prompt, history, system_prompt, context_hint, stream)`
- `list_models()`
- `set_model(name)`
- `unload()`
- `resource_status()`

The existing `StandaloneEngine` and `NetworkEngine` depend on `LocalAIClient`,
not on a concrete backend.

### CustomTransformerBackend

The initial custom backend trains and runs a small decoder-only transformer
using NumPy or an explicit CPU-compatible acceleration option. It will initially
support character or byte-level tokenization so no third-party tokenizer is
required.

It owns:

- Model configuration
- Checkpoint loading and saving
- Forward pass and text generation
- Incremental corpus ingestion
- Training state and training metrics
- CPU memory and generation settings

The first model is expected to be small enough to run on 8 GB RAM. It is an
experiment, not a replacement for the open checkpoint until quality gates pass.

### OpenCheckpointBackend

The open checkpoint backend uses a local GGUF runtime or an equivalent
CPU-compatible local inference library. It does not use Ollama.

It owns:

- GGUF discovery and validation
- Model selection
- Context-window limits
- Token generation and streaming
- CPU thread configuration

The runtime must store license and source information with downloaded models.
Only checkpoints with a license compatible with S.P.I.D.E.R.'s MIT project can
be bundled or recommended.

## Training Pipeline

A repeatable CPU-only pipeline will support increasing model size in stages:

1. Collect a local text corpus and remove passwords, secrets, personal data,
   copyrighted material, and unsafe or non-permitted content.
2. Normalize and tokenize text with a versioned tokenizer.
3. Create deterministic train and validation splits.
4. Train in small batches with checkpoints after each stage.
5. Evaluate perplexity and behavioral prompts against the previous checkpoint.
6. Promote a checkpoint only if resource and quality gates pass.
7. Preserve the previous checkpoint for rollback.

Training configuration and metrics will be written alongside checkpoints.
The first implementation may train a tiny character-level model; later stages
may add a larger vocabulary, longer context, instruction examples, and an open
checkpoint fine-tuning workflow.

## Fallback and Error Handling

Backend selection follows this order:

1. Use the configured default backend if loaded and healthy.
2. Try the next available backend if initialization or generation fails.
3. Return an explicit local-only degraded response if no backend is available.

Fallback must not silently claim that an unavailable backend generated a
response. Errors are logged in the existing logger and returned with a clear
reason.

Examples:

- A missing custom checkpoint does not prevent use of the open checkpoint.
- A missing open checkpoint does not prevent deterministic tools and memory
  handlers.
- A backend that exceeds memory limits is unloaded and reported.
- A stopped or invalid process is not retried indefinitely.

## Context and Memory

The existing `ContextManager` remains responsible for pronoun resolution, topic
tracking, and entity hints. The existing `MemoryManager` remains responsible for
short-term and long-term state.

`LocalAIClient` assembles only the bounded history allowed by the active
backend's context window. It receives conversation context as structured input
and sends no external network request.

The open checkpoint backend must only receive local context selected by
S.P.I.D.E.R. No backend may open network connections independently.

## Configuration

The existing central configuration will be migrated from Ollama-specific fields
to backend-neutral fields:

- `AI_BACKEND`
- `AI_DEFAULT_MODEL`
- `AI_CONTEXT_TURNS`
- `AI_TIMEOUT`
- `AI_STREAM`
- `CUSTOM_MODEL_DIR`
- `OPEN_MODEL_DIR`
- `AI_SYSTEM_PROMPT`

The feature flag `ollama` will be removed or retained only as a deprecated
compatibility key that has no effect. Status and CLI output must no longer tell
users to install Ollama or pull an Ollama model.

## CLI Behavior

Existing slash commands remain where possible:

- `/status` reports active backend, model, memory use, and fallback state.
- `/models` lists discovered custom and open checkpoints.
- `/model <name>` selects an available checkpoint.
- `/train` starts or reports a local training run.
- `/exit` shuts down the runtime and closes model resources.

Model switching must be explicit. Automatic fallback must be visible in status
and logs.

## Security and Privacy

- Inference is local.
- Prompts and chat history are not sent to third-party APIs by the AI runtime.
- Training data is rejected or excluded if it contains credentials or secrets.
- Checkpoints and training manifests may contain no plaintext API keys or
  passwords.
- Downloaded open checkpoints are checksummed and must include license metadata.
- Generation must remain read-only unless a separate execution subsystem is
  explicitly approved.

## Quality Gates

A backend can be active only after:

- It loads without a crash.
- Generation stays within configured CPU and memory limits.
- Streaming produces complete responses or a documented error.
- It passes a repeatable smoke prompt suite.
- It does not expose secrets or training-data-only artifacts.
- Custom checkpoints improve or remain stable on a fixed validation split.
- Model switching and fallback preserve existing CLI behavior.

The initial custom checkpoint will not be promoted based on perplexity alone.
It must demonstrate useful behavior for at least a small set of instruction,
memory, and code-explanation prompts.

## Testing

Focused tests will cover:

- Backend interface compliance.
- Custom checkpoint save/load and round-trip generation.
- Open checkpoint discovery and model switching.
- Streaming and non-streaming chat.
- Fallback order and explicit degraded responses.
- Context-window truncation.
- Invalid or missing model handling.
- Ollama independence: no Ollama process or HTTP call is required.
- Memory and intent behavior with both backends.

The existing `python main.py --test` suite will remain usable. Tests will report
backend availability separately from core S.P.I.D.E.R. health.

## Migration

The migration will be additive where practical:

1. Introduce `LocalAIClient` and `AIBackend`.
2. Adapt the existing router and engine to use `LocalAIClient`.
3. Implement the custom transformer backend.
4. Implement the open checkpoint backend.
5. Add model and training CLI commands.
6. Remove Ollama imports and configuration from runtime code.

Existing memory, neural-lab, network, intent, and permission modules remain
unchanged unless a call site explicitly depends on Ollama.

## Self-Review

- Scope is limited to one runtime sub-project plus two backend adapters.
- The custom model is explicitly experimental and does not claim production
  conversational competence.
- CPU-only feasibility is explicit for both phases.
- Ollama independence is explicit.
- Open checkpoint licensing is a defined prerequisite.
- Fallback, quality gates, privacy, testing, and migration are specified.
