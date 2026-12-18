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
]


def build_negative_cases(valid_config: dict[str, Any]) -> list[tuple[str, str, dict[str, Any]]]:
    bad_uri = copy.deepcopy(valid_config)
    bad_uri["server"]["otel_endpoint"] = "not a valid uri"

    inline_secret = copy.deepcopy(valid_config)
    inline_secret["database"]["postgres"]["dsn_file"] = "postgres://inline-password-not-allowed"

    bad_prov = copy.deepcopy(valid_config)
    bad_prov.setdefault("identity", {})["provisioning_mode"] = "anonymous"

    unknown_top = copy.deepcopy(valid_config)
    unknown_top["unexpected_field"] = True

    return [
        ("invalid otel_endpoint format", "config.schema.json", bad_uri),
        ("inline postgres dsn instead of file:// URI", "config.schema.json", inline_secret),
        ("invalid identity.provisioning_mode enum", "config.schema.json", bad_prov),
        ("additional top-level property rejected", "config.schema.json", unknown_top),
    ]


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

    for example_name, schema_name in EXAMPLE_SCHEMA_PAIRS:
        example_path = EXAMPLES_DIR / example_name
        raw = example_path.read_text(encoding="utf-8")
        doc = json.loads(raw) if example_path.suffix == ".json" else yaml.safe_load(raw)
        if example_name == "config.example.yaml":
            valid_config = doc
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

    for label, schema_name, bad_doc in build_negative_cases(valid_config):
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
