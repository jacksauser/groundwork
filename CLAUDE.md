# CLAUDE.md — groundwork

Guidance for working in this repo.

## What this is

`groundwork` is a small, **vendor-neutral, reusable** library of scaffolding for building
LLM/vision products: typed config helpers, a Storage interface (local + S3), versioned
prompts, a model-provider interface, OTLP telemetry, and a framework-free eval harness.
MIT licensed.

**Core principle:** everything here stays **generic**. Modules accept the proprietary
pieces (prompts, datasets, model calls, objectives) as *inputs* — they never embed them.
If a change only makes sense for one specific product, it does not belong here. Build the
generic capability here first; let consuming projects inject their specifics.

## Setup

```bash
uv sync --extra dev
uv run pre-commit install
```

Optional runtime extras: `s3` (boto3), `env` (python-dotenv), `otel` (OpenTelemetry).

## The check loop (CI and pre-commit enforce these — run before committing)

```bash
uv run ruff check src/ tests/
uv run ruff format src/ tests/
uv run pyright
uv run pytest
```

## Conventions

- Type hints everywhere; `pyright` must be clean.
- Format with `ruff format`, lint with `ruff check` — don't hand-format.
- Keep the **core install dependency-free**: put optional backends behind extras and import
  them lazily inside the code that needs them.
- Tests for every module; framework-free where reasonable.
- Commits and PRs are plain and professional — no emojis, no "Generated with…" lines, no
  self/AI references, no `Co-Authored-By`.

## Releasing (consumers pin by git tag)

1. Make the change generic; add/adjust tests; get the check loop green.
2. Bump `version` in **`pyproject.toml`** and **`src/groundwork/__init__.py`**.
3. `git commit` → `git push` → `git tag vX.Y.Z` → `git push origin vX.Y.Z`.

Downstream projects pin a tag via `[tool.uv.sources]`, so a release is just a new tag.

## Module map

- `groundwork.config` — env / TOML / comma-list helpers, `merge_tiers`.
- `groundwork.storage` — `Storage` ABC + `LocalStorage` + `S3Storage` + `content_address`.
- `groundwork.prompts` — `PromptLibrary` (file-based, versioned).
- `groundwork.providers` — `ModelProvider` / `ProviderResult` / `TokenUsage`.
- `groundwork.telemetry` — `setup_otlp` (no-op unless enabled).
- `groundwork.eval` — `run_eval` / `compute_metrics` / `load_csv_manifest`.
- `templates/deploy/` — parameterized deploy-script starting points (not importable).
