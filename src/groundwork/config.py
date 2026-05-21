"""Small, framework-agnostic configuration helpers.

The reusable pattern: load ``.env`` exactly once, optionally overlay a TOML file,
and parse the handful of env values that are really comma-separated lists. Pair
these with ``pydantic-settings`` for typed settings (see the README) — nothing
here requires it.
"""

from __future__ import annotations

import tomllib
from pathlib import Path

_env_loaded = False


def init_env(dotenv_path: str | Path | None = None) -> None:
    """Load a ``.env`` file into the process environment, at most once.

    Idempotent — safe to call from multiple entry points; only the first call
    does anything. A no-op if ``python-dotenv`` is not installed.
    """
    global _env_loaded
    if _env_loaded:
        return
    try:
        from dotenv import load_dotenv
    except ModuleNotFoundError:
        _env_loaded = True
        return
    load_dotenv(dotenv_path)
    _env_loaded = True


def read_toml(path: str | Path) -> dict:
    """Parse a TOML file into a dict. Returns ``{}`` if the file is absent."""
    p = Path(path)
    if not p.exists():
        return {}
    with open(p, "rb") as f:
        return tomllib.load(f)


def csv_list(value: str) -> list[str]:
    """Parse a comma-separated string into a list, trimming and dropping empties."""
    return [item.strip() for item in value.split(",") if item.strip()]


def csv_set(value: str) -> set[str]:
    """Parse a comma-separated string into a set of non-empty, trimmed items."""
    return set(csv_list(value))


def merge_tiers(
    defaults: dict[str, dict],
    overrides: dict[str, dict] | None = None,
) -> dict[str, dict]:
    """Overlay per-tier override dicts on per-tier defaults.

    Each tier resolves to ``{**defaults[tier], **overrides.get(tier, {})}``.
    ``defaults`` defines the tier set — tiers present only in ``overrides`` are
    ignored. Lets you express usage limits (e.g. anonymous/free/pro) as data with
    config-file overrides, instead of branching logic scattered through the code.
    """
    overrides = overrides or {}
    return {
        name: {**values, **overrides.get(name, {})}
        for name, values in defaults.items()
    }
