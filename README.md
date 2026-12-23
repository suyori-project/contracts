# Suyori Contracts

Versioned Protobuf/ConnectRPC service definitions and Draft 2020-12 JSON Schemas for Suyori servers, clients, operators, and plugins.

The `v1` Protobuf packages (`suyori.*.v1`) and `suyori.io/v1` JSON Schemas are frozen at `v1.0.0`. All changes within `v1` are strictly backward-compatible and validated in CI with Buf `FILE`-level breaking-change checks against `main` and `v1.0.0`.

Dual-licensed under `MIT OR Apache-2.0` so third-party plugins and clients can adopt these contracts under any license.

## Layout

- `proto/suyori/common/v1/` — Shared domain types, canonical references, playback capabilities, and fallback traces.
- `proto/suyori/plugin/v1/` — Base `PluginService` and service definitions for every plugin category.
- `proto/suyori/api/v1/` — Public client API (`Auth`, `Profile`, `Library`, `Media`, `View`, `Playback`, `WatchTogether`, `DataPortability`).
- `proto/suyori/ops/v1/` — Read-only operations and diagnostics API (`OpsService`).
- `proto/suyori/relay/v1/` — Internal server-mediated media relay control-plane API (`RelayControlService`).
- `schemas/v1/` — JSON Schemas for server configuration, catalogs, smart views, presentation shelves, export manifests, and canonical NDJSON export records.
- `examples/v1/` — Validated YAML, JSON, and NDJSON reference examples.

## Validation

```bash
buf build -o /dev/null
buf lint
buf format --diff --exit-code
buf breaking --against '.git#branch=main'
python3 scripts/validate_schemas.py
```

## Documentation & Contributing

- Plugin and architecture guides live in [`suyori-project/docs`](https://github.com/suyori-project/docs).
- Contribution guidelines live in [CONTRIBUTING.md](https://github.com/suyori-project/.github/blob/main/CONTRIBUTING.md).
