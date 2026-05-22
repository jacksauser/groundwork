# Contributing

Thanks for your interest in groundwork. Issues and pull requests are welcome.

## Principles

- **Keep it generic.** Modules accept the proprietary pieces (prompts, datasets, model
  calls, objectives) as *inputs* — they never embed them. Code that only makes sense for
  one specific product doesn't belong here.
- **Keep the core dependency-free.** Optional backends (boto3, OpenTelemetry, python-dotenv)
  live behind extras and are imported lazily inside the code that needs them.
- **Type hints everywhere; tests for every module.**

## Setup

```bash
uv sync --extra dev
uv run pre-commit install
```

## Before opening a PR

CI runs all of these — they should pass locally first:

```bash
uv run ruff check src/ tests/
uv run ruff format src/ tests/
uv run pyright
uv run pytest
```

## Releasing

Maintainers cut releases by tag:

1. Make the change generic; add/adjust tests; get the checks above green.
2. Bump `version` in `pyproject.toml` and `src/groundwork/__init__.py`.
3. Update `CHANGELOG.md`.
4. `git push`, then `git tag vX.Y.Z` and `git push origin vX.Y.Z`.
