# Repository Instructions (`contracts`)

## Scope
SemVer-versioned Protobuf/ConnectRPC wire protocols and JSON Schemas for `suyori-project`.

## Rules
- Preserve `MIT OR Apache-2.0` licensing; never introduce copyleft dependencies.
- Changes within `v1` must remain backward-compatible and pass `buf build`, `buf lint`, `buf format --diff --exit-code`, `buf breaking`, and `python3 scripts/validate_schemas.py`.
- Keep `Anime` (including anime movies), `Show`, and `Movie` strictly separated across all types and schemas.
- Remain strictly protocol-generic; never mention private repositories, unofficial scrapers, or commercial debrid providers.

## Workflow
- Work on topic branches, sign commits (`git commit -S`), and open pull requests against protected `main`.
