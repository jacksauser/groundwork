# groundwork

Reusable, vendor-neutral scaffolding for building LLM/vision products fast.

These are the generic building blocks I keep needing on every new project — extracted
into a clean library I own, so the next product starts from working foundations instead
of a blank file. **Nothing here is tied to any particular product, prompt, or dataset.**

- **MIT licensed**, created 2026-05-21.
- Companion to my [founder playbook](../founder-playbook) — the playbook describes the
  patterns; this is the runnable code for them.

## Install

```bash
uv add groundwork                # core (zero required dependencies)
uv add "groundwork[s3]"          # + boto3 for the S3 storage backend
uv add "groundwork[env]"         # + python-dotenv for init_env()
uv add "groundwork[otel]"        # + OpenTelemetry SDK + OTLP/HTTP exporter
```

## What's in it

### `groundwork.storage` — swap backends by config, not code

```python
from groundwork.storage import LocalStorage, S3Storage, content_address

store = LocalStorage("./uploads")            # or S3Storage("my-bucket", prefix="data")
key = content_address(image_bytes, prefix="uploads", suffix=".jpg")  # sha256 → free dedup
store.save(key, image_bytes)
data = store.read(key)                        # FileNotFoundError if absent
```

Both backends implement the same `Storage` ABC (`save`/`read`). The caller computes the
key; `content_address` gives identical bytes an identical key, so duplicate uploads
collapse for free. `LocalStorage` includes a path-traversal guard and optional
oldest-first pruning.

### `groundwork.prompts` — versioned, file-based prompts

```python
from groundwork.prompts import PromptLibrary

prompts = PromptLibrary("prompts")           # prompts/v1.md, prompts/v2.md, ...
text = prompts.active("v2")                   # falls back to first available if missing
```

Keep prompts as files, choose the active version explicitly (so runs are reproducible),
and fall back with a warning instead of crashing.

### `groundwork.providers` — a swappable model interface

```python
from groundwork.providers import ModelProvider, ProviderResult, TokenUsage

class MyModel(ModelProvider[str]):
    def invoke(self, *, prompt, image=None):
        # ... call the vendor SDK ...
        return ProviderResult(output="...", usage=TokenUsage(input_tokens=42, output_tokens=17))
```

The model sits behind a tiny interface, so swapping vendors is a new implementation, not
a refactor — and token usage rides back in the same return type, centralizing cost
tracking.

### `groundwork.config` — env + TOML + comma-lists

```python
from groundwork.config import init_env, read_toml, csv_list, csv_set

init_env()                                    # load .env once, idempotent
cfg = read_toml("app.toml")                   # {} if absent
origins = csv_list(os.environ.get("CORS_ORIGINS", ""))
```

Pair with `pydantic-settings` for typed settings — these helpers cover the bits it
doesn't (one-shot dotenv load, TOML overlay, comma-separated env parsing).

### `groundwork.telemetry` — OTLP, off by default

```python
from groundwork.telemetry import setup_otlp

setup_otlp(
    enabled=settings.otel_enabled,           # False in dev/test → complete no-op
    endpoint="https://collector.example/api/default",
    service_name="my-api",
    headers="Authorization=Basic <b64>,stream-name=default",
    instrumentors=[lambda: FastAPIInstrumentor.instrument_app(app)],  # app-specific
)
```

Wires global tracer + meter providers to an OTLP/HTTP collector and returns whether it
activated. Emits nothing unless explicitly enabled with an endpoint, so local dev and
tests stay silent. Framework instrumentation (FastAPI, SQLAlchemy, boto) is the caller's
concern — pass it as `instrumentors`.

## Develop

```bash
uv sync --extra dev
uv run pytest
uv run ruff check src/ tests/
```

## License

MIT — see [LICENSE](LICENSE).
