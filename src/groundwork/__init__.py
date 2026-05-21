"""groundwork — reusable scaffolding for building LLM/vision products fast.

Generic, vendor-neutral building blocks extracted from real projects:

- ``groundwork.config``    — env + TOML + comma-list config helpers
- ``groundwork.storage``   — a Storage interface with local + S3 backends
- ``groundwork.prompts``   — file-based, versioned prompt loading
- ``groundwork.providers`` — a swappable model-provider interface
- ``groundwork.telemetry`` — OTLP tracing/metrics setup, a no-op unless enabled
- ``groundwork.eval``      — a framework-free accuracy/precision/recall harness

Nothing here is tied to any particular product, prompt, or dataset.
"""

__version__ = "0.1.1"
