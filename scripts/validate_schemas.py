#!/usr/bin/env python3
"""Validate all JSON Schemas and reference YAML/JSON examples in contracts."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import jsonschema
import yaml
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parent.parent
SCHEMAS_DIR = ROOT / "schemas" / "v1"
EXAMPLES_DIR = ROOT / "examples" / "v1"

EXAMPLE_SCHEMA_PAIRS = [
    ("config.example.yaml", "config.schema.json"),
    ("catalogs.example.yaml", "catalog-bundle.schema.json"),
    ("smart-views.example.yaml", "smart-view-bundle.schema.json"),
    ("shelves.example.yaml", "shelf-bundle.schema.json"),
    ("export-manifest.example.json", "export-manifest.schema.json"),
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
    ok = True

    for example_name, schema_name in EXAMPLE_SCHEMA_PAIRS:
        example_path = EXAMPLES_DIR / example_name
        raw = example_path.read_text(encoding="utf-8")
        doc = json.loads(raw) if example_path.suffix == ".json" else yaml.safe_load(raw)
        validator = jsonschema.Draft202012Validator(loaded[schema_name], registry=registry)
        errors = sorted(validator.iter_errors(doc), key=lambda err: list(err.path))
        if errors:
            ok = False
            print(f"[FAIL] {example_name} against {schema_name}:", file=sys.stderr)
            for err in errors:
                loc = ".".join(str(part) for part in err.path) or "<root>"
                print(f"  - {loc}: {err.message}", file=sys.stderr)
        else:
            print(f"[example ok] {example_name} -> {schema_name}")

    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
