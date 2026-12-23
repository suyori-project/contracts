#!/usr/bin/env python3
"""Validate all JSON Schemas, reference examples, and negative rejection cases in contracts."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import jsonschema
import yaml
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parent.parent
SCHEMAS_DIR = ROOT / "schemas" / "v1"
EXAMPLES_DIR = ROOT / "examples" / "v1"


def build_format_checker() -> jsonschema.FormatChecker:
    checker = copy.deepcopy(jsonschema.Draft202012Validator.FORMAT_CHECKER)

    @checker.checks("uri", ValueError)
    def check_uri(instance: object) -> bool:
        if not isinstance(instance, str):
            return True
        if any(ch.isspace() for ch in instance):
            return False
        parsed = urlparse(instance)
        return bool(parsed.scheme) and (bool(parsed.netloc) or parsed.scheme in {"file", "unix"})

    return checker


EXAMPLE_SCHEMA_PAIRS = [
    ("config.example.yaml", "config.schema.json"),
    ("catalogs.example.yaml", "catalog-bundle.schema.json"),
    ("smart-views.example.yaml", "smart-view-bundle.schema.json"),
    ("shelves.example.yaml", "shelf-bundle.schema.json"),
    ("export-manifest.example.json", "export-manifest.schema.json"),
    ("export-user-manifest.example.json", "export-manifest.schema.json"),
]


def build_negative_cases(
    valid_config: dict[str, Any], valid_manifest: dict[str, Any]
) -> list[tuple[str, str, dict[str, Any]]]:
    bad_uri = copy.deepcopy(valid_config)
    bad_uri["server"]["otel_endpoint"] = "not a valid uri"

    inline_secret = copy.deepcopy(valid_config)
    inline_secret["database"]["postgres"]["dsn_file"] = "postgres://inline-password-not-allowed"

    bad_prov = copy.deepcopy(valid_config)
    bad_prov.setdefault("identity", {})["provisioning_mode"] = "anonymous"

    unknown_top = copy.deepcopy(valid_config)
    unknown_top["unexpected_field"] = True

    cases = [
        ("invalid otel_endpoint format", "config.schema.json", bad_uri),
        ("inline postgres dsn instead of file:// URI", "config.schema.json", inline_secret),
        ("invalid identity.provisioning_mode enum", "config.schema.json", bad_prov),
        ("additional top-level property rejected", "config.schema.json", unknown_top),
    ]

    profile = valid_config["ranking_profiles"]["anime_archival"]
    for change in [
        {"exclude_tags": ["dv_only", "dv_only"]},
        {"exclude_tags": ["cam "]},
        {"preferred_audio_languages": ["  "]},
        {"preferred_subtitle_languages": ["en", "en"]},
        {"preferred_groups": [""]},
        {"blocked_groups": [" group"]},
        {"min_episode_size_bytes": -1},
        {"max_episode_size_bytes": 2**64},
        {"min_bitrate_kbps": 0},
        {"max_bitrate_kbps": 2**32},
        {"discovery_cache_ttl_seconds": -1},
        {"discovery_cache_ttl_seconds": 3601},
        {"discovery_cache_ttl_seconds": 2.5},
        {"indexer_budgets": {"Bad ID": {"timeout_ms": 500}}},
        {"indexer_budgets": {"indexer_prowlarr": {}}},
        {"indexer_budgets": {"indexer_prowlarr": {"timeout_ms": 99}}},
        {"indexer_budgets": {"indexer_prowlarr": {"timeout_ms": 120001}}},
        {"indexer_budgets": {"indexer_prowlarr": {"timeout_ms": 500, "enabled": True}}},
    ]:
        doc = {**valid_config, "ranking_profiles": {"anime_archival": {**profile, **change}}}
        cases.append((f"invalid ranking setting {change}", "config.schema.json", doc))

    variant = valid_config["client_variants"][0]
    for label, invalid in [
        ("empty client match", {**variant, "match": {}}),
        ("unknown client trait", {**variant, "match": {"engine": "mpv"}}),
        ("blank platform", {**variant, "match": {"platform": "  "}}),
        ("non-string player engine", {**variant, "match": {"player_engine": 42}}),
        ("empty User-Agent match", {**variant, "match": {"user_agent_contains": ""}}),
        ("missing client policy", {"id": "web", "match": {"platform": "web"}}),
        ("invalid policy identifier", {**variant, "ranking_profile": "Bad ID"}),
        ("inline policy", {**variant, "delivery_policy": {"allow_video_transcode": True}}),
        ("client override of acquisition guard", {**variant, "cached_only": False}),
    ]:
        cases.append((label, "config.schema.json", {**valid_config, "client_variants": [invalid]}))

    profile_id = next(iter(valid_config["profile_policy_overrides"]))
    for label, overrides in [
        ("invalid profile UUID", {"deadbeef": {"ranking_profile": "one"}}),
        ("empty profile override", {profile_id: {}}),
        ("unknown profile policy", {profile_id: {"role": "admin"}}),
        ("invalid profile policy name", {profile_id: {"delivery_policy": ""}}),
    ]:
        bad_config = {**valid_config, "profile_policy_overrides": overrides}
        cases.append((label, "config.schema.json", bad_config))

    for threshold in (0, 101, 88.5):
        bad_config = {**valid_config, "prewarm_threshold_percent": threshold}
        cases.append((f"invalid prewarm threshold {threshold}", "config.schema.json", bad_config))

    bad_rank_key = {**valid_config, "ranking_profiles": {"Bad Profile": profile}}
    bad_deliv_key = {
        **valid_config,
        "delivery_policies": {
            "Bad Policy": valid_config["delivery_policies"]["direct_first_hw_fallback"]
        },
    }
    bad_role_key = copy.deepcopy(valid_config)
    bad_role_key["identity"]["rbac"]["roles"]["Bad Role"] = {"ops_read": False}
    bad_group_key = copy.deepcopy(valid_config)
    bad_group_key["identity"]["rbac"]["group_mappings"][""] = ["member"]
    bad_secret_key = copy.deepcopy(valid_config)
    bad_secret_key["plugins"][0]["secret_files"][""] = "file:///run/secrets/a"
    bad_fallback_key = copy.deepcopy(valid_config)
    bad_fallback_key["library_sync"]["trackers"][0]["status_fallback_map"] = {
        "on_hold": "paused"
    }
    bad_bitrate = copy.deepcopy(valid_config)
    bad_bitrate["delivery_policies"]["direct_first_hw_fallback"]["max_video_bitrate_kbps"] = 0
    dup_proto = {
        **valid_config,
        "ranking_profiles": {
            "anime_archival": {**profile, "allowed_protocols": ["http_direct", "http_direct"]}
        },
    }
    empty_endpoint = copy.deepcopy(valid_config)
    empty_endpoint["infrastructure"]["event_bus"]["endpoint"] = ""
    cases.extend(
        [
            ("invalid ranking_profiles key", "config.schema.json", bad_rank_key),
            ("invalid delivery_policies key", "config.schema.json", bad_deliv_key),
            ("invalid identity.rbac.roles key", "config.schema.json", bad_role_key),
            ("empty group_mappings key", "config.schema.json", bad_group_key),
            ("empty plugin secret_files key", "config.schema.json", bad_secret_key),
            ("invalid status_fallback_map key", "config.schema.json", bad_fallback_key),
            ("zero delivery max_video_bitrate_kbps", "config.schema.json", bad_bitrate),
            ("duplicate allowed_protocols", "config.schema.json", dup_proto),
            ("empty infra backend endpoint", "config.schema.json", empty_endpoint),
        ]
    )

    relay = valid_config["media_relay"]
    rev = relay["revocation"]
    for label, override in [
        ("media_relay missing ticket_signing_key_file", {k: v for k, v in relay.items() if k != "ticket_signing_key_file"}),
        ("media_relay missing control_endpoint", {k: v for k, v in relay.items() if k != "control_endpoint"}),
        ("media_relay inline ticket_signing_key_file", {**relay, "ticket_signing_key_file": "inline-secret"}),
        ("media_relay inline control_auth_token_file", {**relay, "control_auth_token_file": "inline-token"}),
        ("media_relay protocol-relative public_base_url", {**relay, "public_base_url": "//evil.example.org/media"}),
        ("media_relay unsupported public_base_url scheme", {**relay, "public_base_url": "ftp://media.example.org/media"}),
        ("media_relay relative internal_base_url", {**relay, "internal_base_url": "/media"}),
        ("media_relay invalid control_endpoint scheme", {**relay, "control_endpoint": "suyori-core:9091"}),
        ("media_relay ticket_ttl_seconds below minimum", {**relay, "ticket_ttl_seconds": 4}),
        ("media_relay ticket_ttl_seconds above maximum", {**relay, "ticket_ttl_seconds": 86401}),
        ("media_relay revocation heartbeat_seconds zero", {**relay, "revocation": {**rev, "heartbeat_seconds": 0}}),
        ("media_relay revocation staleness_window_seconds below minimum", {**relay, "revocation": {**rev, "staleness_window_seconds": 4}}),
        ("media_relay revocation replay_buffer_size below minimum", {**relay, "revocation": {**rev, "replay_buffer_size": 32}}),
        ("media_relay additional property rejected", {**relay, "unexpected": True}),
        ("media_relay.revocation additional property rejected", {**relay, "revocation": {**rev, "unexpected": True}}),
    ]:
        cases.append((label, "config.schema.json", {**valid_config, "media_relay": override}))

    for label, numbering in [
        ("invalid metadata numbering plugin ID", ["Bad ID"]),
        ("duplicate metadata numbering plugin IDs", ["metadata_anidb", "metadata_anidb"]),
    ]:
        bad_num = copy.deepcopy(valid_config)
        bad_num["metadata"]["domain_precedence"]["anime"]["numbering"] = numbering
        cases.append((label, "config.schema.json", bad_num))

    delivery = valid_config["delivery_policies"]["direct_first_hw_fallback"]
    for label, change in [
        ("zero max_failover_attempts", {"max_failover_attempts": 0}),
        ("max_failover_attempts above maximum", {"max_failover_attempts": 21}),
        ("resolution_deadline_ms below minimum", {"resolution_deadline_ms": 99}),
        ("resolution_deadline_ms above maximum", {"resolution_deadline_ms": 120001}),
    ]:
        bad_deliv = {**valid_config, "delivery_policies": {"direct_first_hw_fallback": {**delivery, **change}}}
        cases.append((label, "config.schema.json", bad_deliv))

    for label, change in [
        ("unknown archive stream type", {"record_type": "login_sessions"}),
        ("checksum is not SHA-256 hex", {"sha256": "1234"}),
        ("negative stream count", {"record_count": -1}),
        ("stream outside archive data directory", {"path": "data/../profiles.ndjson"}),
    ]:
        stream = {**valid_manifest["streams"][0], **change}
        bad_manifest = {**valid_manifest, "streams": [stream]}
        cases.append((label, "export-manifest.schema.json", bad_manifest))
    with_secrets = {**valid_manifest, "includes_secrets": True}
    cases.append(("archive contains secrets", "export-manifest.schema.json", with_secrets))
    unknown_scope = {**valid_manifest, "scope": "household"}
    cases.append(("invalid archive scope", "export-manifest.schema.json", unknown_scope))

    views = yaml.safe_load((EXAMPLES_DIR / "smart-views.example.yaml").read_text())
    views["views"][0]["builtin"] = "unknown_preset"
    cases.append(("unknown SmartView preset", "smart-view-bundle.schema.json", views))

    bad_prefs_presence = {
        "profile_id": "019b2e80-7f00-7000-8000-000000000001",
        "preferred_audio_languages": ["ja"],
        "preferred_subtitle_languages": ["en"],
        "auto_skip_intro": True,
        "auto_skip_outro": False,
        "prefer_original_audio": True,
        "presence_plugin_id": "presence_discord",
    }
    bad_prefs_mode = {
        "profile_id": "019b2e80-7f00-7000-8000-000000000001",
        "preferred_audio_languages": ["ja"],
        "preferred_subtitle_languages": ["en"],
        "auto_skip_intro": True,
        "auto_skip_outro": False,
        "prefer_original_audio": True,
        "stream_selection_mode": "manual",
    }
    cases.extend(
        [
            ("presence consent forbidden in export preferences", "export-record.schema.json", bad_prefs_presence),
            ("invalid stream_selection_mode in export preferences", "export-record.schema.json", bad_prefs_mode),
        ]
    )
    return cases


def main() -> int:
    loaded: dict[str, dict[str, Any]] = {}
    resources = []

    for schema_path in sorted(SCHEMAS_DIR.glob("*.schema.json")):
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
        loaded[schema_path.name] = schema
        if "$id" in schema:
            resources.append((schema["$id"], Resource.from_contents(schema)))
        resources.append((schema_path.name, Resource.from_contents(schema)))
        print(f"[schema ok] {schema_path.name}")

    registry = Registry().with_resources(resources)
    format_checker = build_format_checker()
    ok = True
    valid_config: dict[str, Any] = {}
    valid_manifest: dict[str, Any] = {}

    for example_name, schema_name in EXAMPLE_SCHEMA_PAIRS:
        example_path = EXAMPLES_DIR / example_name
        raw = example_path.read_text(encoding="utf-8")
        doc = json.loads(raw) if example_path.suffix == ".json" else yaml.safe_load(raw)
        if example_name == "config.example.yaml":
            valid_config = doc
        if example_name == "export-manifest.example.json":
            valid_manifest = doc
        validator = jsonschema.Draft202012Validator(
            loaded[schema_name],
            registry=registry,
            format_checker=format_checker,
        )
        errors = sorted(validator.iter_errors(doc), key=lambda err: list(err.path))
        if errors:
            ok = False
            print(f"[FAIL] {example_name} against {schema_name}:", file=sys.stderr)
            for err in errors:
                loc = ".".join(str(part) for part in err.path) or "<root>"
                print(f"  - {loc}: {err.message}", file=sys.stderr)
        else:
            print(f"[example ok] {example_name} -> {schema_name}")

    optional_keys = {
        "client_variants",
        "media_relay",
        "profile_policy_overrides",
        "prewarm_threshold_percent",
    }
    legacy = copy.deepcopy(
        {key: value for key, value in valid_config.items() if key not in optional_keys}
    )
    legacy["metadata"]["domain_precedence"]["anime"].pop("numbering", None)
    for policy in legacy["delivery_policies"].values():
        policy.pop("max_failover_attempts", None)
        policy.pop("resolution_deadline_ms", None)
        policy["prefer_direct_redirect"] = True
    config_validator = jsonschema.Draft202012Validator(
        loaded["config.schema.json"], registry=registry, format_checker=format_checker
    )
    legacy["ranking_profiles"] = {"anime_archival": {"cached_only": True}}
    config_validator.validate(legacy)
    print("[example ok] v1.0 legacy config (deprecated prefer_direct_redirect, no v1.1 keys)")

    minimal_relay = {
        **legacy,
        "media_relay": {
            "public_base_url": "/media",
            "control_endpoint": "unix:///run/suyori/relay-control.sock",
            "ticket_signing_key_file": "file:///run/secrets/media-relay/ticket-signing-key",
        },
    }
    config_validator.validate(minimal_relay)
    print("[example ok] minimal media_relay with same-origin /media prefix and unix control socket")

    assert (
        loaded["config.schema.json"]["properties"]["delivery_policies"]["additionalProperties"][
            "properties"
        ]["prefer_direct_redirect"].get("deprecated")
        is True
    ), "prefer_direct_redirect must be marked deprecated in config.schema.json"
    print("[schema ok] delivery_policies.*.prefer_direct_redirect marked deprecated")

    for attempts, deadline in ((1, 100), (20, 120000)):
        bounded = copy.deepcopy(legacy)
        bounded["delivery_policies"]["direct_first_hw_fallback"]["max_failover_attempts"] = attempts
        bounded["delivery_policies"]["direct_first_hw_fallback"]["resolution_deadline_ms"] = deadline
        config_validator.validate(bounded)
        print(f"[example ok] bounded failover attempts={attempts} deadline_ms={deadline}")

    for seconds in (0, 3600):
        profile = {"discovery_cache_ttl_seconds": seconds}
        config_validator.validate({**legacy, "ranking_profiles": {"anime_archival": profile}})
        print(f"[example ok] discovery cache lifetime {seconds}s")

    views = yaml.safe_load((EXAMPLES_DIR / "smart-views.example.yaml").read_text())
    smart_views = jsonschema.Draft202012Validator(
        loaded["smart-view-bundle.schema.json"], registry=registry, format_checker=format_checker
    )
    for preset in (
        "continue_watching",
        "next_up",
        "missed_sequels",
        "sequels_missed",
        "sequels_you_missed",
        "plan_to_watch",
    ):
        views["views"][0]["builtin"] = preset
        smart_views.validate(views)
        print(f"[preset ok] {preset}")

    record_validator = jsonschema.Draft202012Validator(
        loaded["export-record.schema.json"], registry=registry, format_checker=format_checker
    )
    ndjson_lines = [
        line
        for line in (EXAMPLES_DIR / "export-records.example.ndjson")
        .read_text(encoding="utf-8")
        .splitlines()
        if line.strip()
    ]
    assert len(ndjson_lines) == 7, f"expected 7 NDJSON record shapes, got {len(ndjson_lines)}"
    for idx, line in enumerate(ndjson_lines, start=1):
        record_validator.validate(json.loads(line))
    print(f"[example ok] export-records.example.ndjson ({len(ndjson_lines)} records) -> export-record.schema.json")

    for label, schema_name, bad_doc in build_negative_cases(valid_config, valid_manifest):
        validator = jsonschema.Draft202012Validator(
            loaded[schema_name],
            registry=registry,
            format_checker=format_checker,
        )
        errors = list(validator.iter_errors(bad_doc))
        if not errors:
            ok = False
            print(f"[FAIL] negative case unexpectedly passed: {label}", file=sys.stderr)
        else:
            print(f"[negative ok] rejected: {label} ({errors[0].message})")

    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
