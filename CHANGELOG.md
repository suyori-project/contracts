# Changelog

All notable changes to `suyori-project/contracts` are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this repository adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-23

### Added
- Frozen `suyori.common.v1`, `suyori.plugin.v1`, `suyori.api.v1`, and `suyori.ops.v1` Protobuf/ConnectRPC contracts covering all 16 plugin categories, 8 Public API services, and the isolated read-only `OpsService`.
- Explicit presence on `EpisodeRef.episode_number` to distinguish Episode 0 specials/prologues from unset values.
- `clear_started_at` and `clear_completed_at` flags on `RemoteLibraryEntry` for bidirectional tracker date clearing.
- `PlaybackResumeState` with read-side `LibraryEntry.resume` and `GetMediaResponse.episode_progress` fields.
- `GetSubtitleCapabilities` on `SubtitlesPluginService` and `GetEnrichmentCapabilities` on `PlaybackEnrichmentPluginService`.
- Frozen Draft 2020-12 JSON Schemas (`suyori.io/v1`): `config.schema.json` (including `server.ops_auth_required`, `delivery_policies.*.max_video_bitrate_kbps`, identifier `propertyNames`, `uniqueItems`, and non-empty backend endpoints), `catalog-bundle.schema.json`, `smart-view-bundle.schema.json`, `shelf-bundle.schema.json`, `export-manifest.schema.json`, and `export-record.schema.json` covering all 7 canonical NDJSON export record streams.
- Blocking Buf `FILE`-level breaking-change enforcement (`enforce_breaking: true`) in CI against `main` and `v1.0.0`.
