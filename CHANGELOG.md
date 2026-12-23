# Changelog

All notable changes to `suyori-project/contracts` are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this repository adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- `suyori.relay.v1.RelayControlService` (`proto/suyori/relay/v1/relay.proto`) with `ResolveRelayGrant`, `RenewRelayGrant`, and `WatchRevocations` (streaming `WatchRevocationsResponse` wrapping `RevocationEvent`) for stateless `/media/` relay transport grants, transparent upstream URL renewal, and active cross-replica session revocation.
- Provider-agnostic capability and identity declarations:
  - `LibraryCapabilities.native_id_provider` (`16`) and `LibraryCapabilities.supported_id_providers` (`17`).
  - `MetadataCapabilities.native_id_provider` (`8`).
  - `RecommendationCapabilities.supported_seed_id_providers` (`4`).
  - `SubtitleCapabilities.supported_hash_algorithms` (`7`) and `SearchSubtitlesRequest.file_hashes` (`7`).
  - `ExternalId.globally_unique_episode_id` (`6`) with normalized value contract documentation.
  - `TrackerLinkSummary.plugin_display_name` (`7`) and `SyncConflict.plugin_display_name` (`9`).
- Additive WebGPU and supplemental playback capabilities on `ClientCapabilities`: `supports_webgpu` (`16`), `supplemental_video_codecs` (`17`), `supplemental_audio_codecs` (`18`), `supported_subtitle_renderers` (`19`), and `supports_tone_mapping` (`20`).
- Additive `schemas/v1/config.schema.json` declarations: `media_relay` configuration block (public/internal base URLs, control listener/endpoint/auth file, ticket TTL, signing key `file://` reference, and revocation settings), `metadata.domain_precedence.<domain>.numbering`, and bounded playback failover controls (`max_failover_attempts`, `resolution_deadline_ms`) on `delivery_policies.*`.

### Deprecated
- Marked `DELIVERY_MODE_DIRECT_REDIRECT`, `ClientCapabilities.supports_direct_redirect`, `SourceCapabilities.supports_direct_redirect`, `ResolveStreamRequest.prefer_direct_redirect`, and `delivery_policies.*.prefer_direct_redirect` as deprecated in favor of server-mediated `/media/` delivery (`DELIVERY_MODE_DIRECT_STREAM`), while preserving full `v1.0.0` wire and schema compatibility.

## [1.0.0] - 2026-12-23

### Added
- Frozen `suyori.common.v1`, `suyori.plugin.v1`, `suyori.api.v1`, and `suyori.ops.v1` Protobuf/ConnectRPC contracts covering all 16 plugin categories, 8 Public API services, and the isolated read-only `OpsService`.
- Explicit presence on `EpisodeRef.episode_number` to distinguish Episode 0 specials/prologues from unset values.
- `clear_started_at` and `clear_completed_at` flags on `RemoteLibraryEntry` for bidirectional tracker date clearing.
- `PlaybackResumeState` with read-side `LibraryEntry.resume` and `GetMediaResponse.episode_progress` fields.
- `GetSubtitleCapabilities` on `SubtitlesPluginService` and `GetEnrichmentCapabilities` on `PlaybackEnrichmentPluginService`.
- Frozen Draft 2020-12 JSON Schemas (`suyori.io/v1`): `config.schema.json` (including `server.ops_auth_required`, `delivery_policies.*.max_video_bitrate_kbps`, identifier `propertyNames`, `uniqueItems`, and non-empty backend endpoints), `catalog-bundle.schema.json`, `smart-view-bundle.schema.json`, `shelf-bundle.schema.json`, `export-manifest.schema.json`, and `export-record.schema.json` covering all 7 canonical NDJSON export record streams.
- Blocking Buf `FILE`-level breaking-change enforcement (`enforce_breaking: true`) in CI against `main` and `v1.0.0`.
