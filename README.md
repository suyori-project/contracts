# Suyori Contracts

> **Pre-release (`0.x`, unfrozen):** The `v1` Protobuf packages and JSON Schemas are actively evolving while Milestone 1 end-to-end verification is underway. Wire stability will be frozen when `v1.0.0` is tagged. Track progress on the [Suyori Roadmap](https://github.com/orgs/suyori-project/projects/1).

Versioned Protobuf/ConnectRPC service definitions and Draft 2020-12 JSON Schemas for Suyori servers, clients, operators, and plugins.

Dual-licensed under `MIT OR Apache-2.0` so third-party plugins and clients can adopt these contracts under any license.

## Layout

- `proto/suyori/common/v1/` — Shared domain types, canonical references, playback capabilities, and fallback traces.
- `proto/suyori/plugin/v1/` — Base `PluginService` and service definitions for every plugin category.
- `proto/suyori/api/v1/` — Public client API (`Auth`, `Profile`, `Library`, `Media`, `View`, `Playback`, `WatchTogether`).
- `proto/suyori/ops/v1/` — Read-only operations and diagnostics API (`OpsService`).
- `schemas/v1/` — JSON Schemas for server configuration, catalogs, smart views, presentation shelves, and export archives.
- `examples/v1/` — Validated YAML and JSON reference examples.

## Validation

```bash
buf build -o /dev/null
buf lint
buf format --diff --exit-code
python3 scripts/validate_schemas.py
```

## Documentation & Contributing

- Plugin and architecture guides live in [`suyori-project/docs`](https://github.com/suyori-project/docs).
- Contribution guidelines live in [CONTRIBUTING.md](https://github.com/suyori-project/.github/blob/main/CONTRIBUTING.md).
