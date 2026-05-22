# Changelog

Notable changes per release. Versions follow [semantic versioning](https://semver.org/);
consumers pin a git tag.

## [0.1.1] - 2026-05-21

### Fixed
- `LocalStorage` no longer prunes while under the file cap. Previously, when the directory
  held more than one file but fewer than `max_files`, it deleted the *newest* files instead
  of nothing.

## [0.1.0] - 2026-05-21

### Added
- Initial release.
- `groundwork.config` — `init_env`, `read_toml`, `csv_list`/`csv_set`, `merge_tiers`.
- `groundwork.storage` — `Storage` ABC, `LocalStorage`, `S3Storage`, `content_address`.
- `groundwork.prompts` — `PromptLibrary` (file-based, versioned).
- `groundwork.providers` — `ModelProvider`, `ProviderResult`, `TokenUsage`.
- `groundwork.telemetry` — `setup_otlp` (no-op unless enabled).
- `groundwork.eval` — `run_eval`, `compute_metrics`, `load_csv_manifest`.
- Parameterized deploy-script templates under `templates/deploy/`.

[0.1.1]: https://github.com/jacksauser/groundwork/releases/tag/v0.1.1
[0.1.0]: https://github.com/jacksauser/groundwork/releases/tag/v0.1.0
