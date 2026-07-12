#!/usr/bin/env python3
"""Offline integrity and semantic validation for Trading-Agent-KB v2."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
from typing import Any, Dict, Iterable, List

import yaml
from jsonschema import Draft202012Validator, FormatChecker

import build_kb

ROOT = Path(__file__).resolve().parents[1]


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def duplicate_ids(value: Any, location: str, errors: List[str]) -> None:
    """Reject duplicate IDs within any individual JSON/YAML collection."""
    if isinstance(value, list):
        ids = [item.get("id") for item in value if isinstance(item, dict) and "id" in item]
        duplicates = sorted({item for item in ids if ids.count(item) > 1}, key=str)
        if duplicates:
            errors.append("duplicate IDs at %s: %s" % (location, ", ".join(map(str, duplicates))))
        for index, item in enumerate(value):
            duplicate_ids(item, "%s[%d]" % (location, index), errors)
    elif isinstance(value, dict):
        for key, item in value.items():
            duplicate_ids(item, "%s.%s" % (location, key), errors)


def parse_structured(errors: List[str]) -> Dict[str, Any]:
    parsed: Dict[str, Any] = {}
    excluded = {ROOT / ".git"}
    for path in sorted(ROOT.rglob("*.json")):
        if any(parent.name in {".git", "__pycache__"} for parent in path.parents):
            continue
        relative = path.relative_to(ROOT).as_posix()
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
            parsed[relative] = value
            duplicate_ids(value, relative, errors)
        except Exception as error:
            errors.append("invalid JSON %s: %s" % (relative, error))
    for path in sorted(ROOT.rglob("*.yaml")) + sorted(ROOT.rglob("*.yml")):
        if any(parent.name in {".git", "__pycache__"} for parent in path.parents):
            continue
        relative = path.relative_to(ROOT).as_posix()
        try:
            value = yaml.safe_load(path.read_text(encoding="utf-8"))
            parsed[relative] = value
            duplicate_ids(value, relative, errors)
        except Exception as error:
            errors.append("invalid YAML %s: %s" % (relative, error))
    for path in sorted(ROOT.rglob("*.jsonl")):
        relative = path.relative_to(ROOT).as_posix()
        rows = []
        try:
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if not line.strip():
                    continue
                try:
                    rows.append(json.loads(line))
                except Exception as error:
                    errors.append("invalid JSONL %s:%d: %s" % (relative, number, error))
            parsed[relative] = rows
            duplicate_ids(rows, relative, errors)
        except Exception as error:
            errors.append("unreadable JSONL %s: %s" % (relative, error))
    return parsed


def validate_schemas(parsed: Dict[str, Any], errors: List[str]) -> None:
    schemas: Dict[str, Any] = {}
    for path in sorted((ROOT / "schemas").glob("*.json")):
        relative = path.relative_to(ROOT).as_posix()
        schema = parsed.get(relative)
        if schema is None:
            continue
        try:
            Draft202012Validator.check_schema(schema)
            schemas[path.name] = schema
        except Exception as error:
            errors.append("invalid Draft 2020-12 schema %s: %s" % (relative, error))

    format_checker = FormatChecker()
    fixture_dir = ROOT / "tests" / "fixtures"
    for path in sorted(fixture_dir.glob("*.json")):
        try:
            instance = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if {"snapshot_id", "instrument", "sources"} <= set(instance) and "market_snapshot.schema.json" in schemas:
            validator = Draft202012Validator(schemas["market_snapshot.schema.json"], format_checker=format_checker)
            for error in validator.iter_errors(instance):
                errors.append("fixture %s violates market snapshot schema: %s" % (path.name, error.message))
        elif {"snapshot_id", "decision", "quality_band"} <= set(instance) and "agent_output.schema.json" in schemas:
            validator = Draft202012Validator(schemas["agent_output.schema.json"], format_checker=format_checker)
            for error in validator.iter_errors(instance):
                errors.append("fixture %s violates agent output schema: %s" % (path.name, error.message))

    # Validate root-level examples when schemas acquire them; currently this is a no-op.
    for name, schema in schemas.items():
        for index, example in enumerate(schema.get("examples", [])):
            validator = Draft202012Validator(schema, format_checker=format_checker)
            for error in validator.iter_errors(example):
                errors.append("schema example %s[%d] is invalid: %s" % (name, index, error.message))


def validate_rules(parsed: Dict[str, Any], errors: List[str]) -> None:
    policy = parsed.get("rules/v2/decision_policy.yaml", {}) or {}
    rules = policy.get("veto_rules", [])
    priorities = [rule.get("priority") for rule in rules]
    if any(not isinstance(priority, int) for priority in priorities):
        errors.append("veto rule priorities must be integers")
    elif priorities != sorted(priorities) or len(priorities) != len(set(priorities)):
        errors.append("veto rule priorities must be unique and ascending")
    if policy.get("stop_after_veto") is not True:
        errors.append("decision policy must stop_after_veto")

    scoring = parsed.get("rules/v2/scoring.yaml", {}) or {}
    groups = scoring.get("groups", [])
    if sum(group.get("cap", 0) for group in groups) != scoring.get("maximum_score"):
        errors.append("scoring group caps do not equal maximum_score")
    bands = scoring.get("bands", [])
    if bands:
        if bands[0].get("min_inclusive") != scoring.get("minimum_score"):
            errors.append("score bands do not start at minimum_score")
        for left, right in zip(bands, bands[1:]):
            if left.get("max_exclusive") != right.get("min_inclusive"):
                errors.append("score bands overlap or have a gap between %s and %s" % (left.get("id"), right.get("id")))
        if bands[-1].get("max_inclusive") != scoring.get("maximum_score"):
            errors.append("score bands do not end at maximum_score")


def validate_rag(errors: List[str]) -> None:
    metadata_path = ROOT / "rag" / "metadata" / "chunks.jsonl"
    try:
        rows = [json.loads(line) for line in metadata_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    except Exception as error:
        errors.append("cannot validate RAG metadata: %s" % error)
        return
    ids = [row.get("id") for row in rows]
    if ids != sorted(ids) or len(ids) != len(set(ids)):
        errors.append("RAG chunk IDs must be unique and sorted")
    required = {"id", "source_path", "section", "line_start", "line_end", "version", "sha256"}
    chunk_text = (ROOT / "rag" / "chunks" / "chunks.md").read_text(encoding="utf-8")
    for row in rows:
        if set(row) != required:
            errors.append("RAG metadata fields are invalid for %s" % row.get("id"))
            continue
        source = ROOT / row["source_path"]
        try:
            source = build_kb._contained(source, ROOT / "knowledge")
        except (ValueError, OSError):
            errors.append("RAG source is not curated knowledge: %s" % row["source_path"])
            continue
        if not source.is_file():
            errors.append("RAG source does not exist: %s" % row["source_path"])
            continue
        lines = source.read_text(encoding="utf-8").splitlines()
        start, end = row["line_start"], row["line_end"]
        if not isinstance(start, int) or not isinstance(end, int) or start < 1 or end < start or end > len(lines):
            errors.append("invalid RAG line range for %s" % row["id"])
            continue
        content = "\n".join(lines[start - 1:end]).strip() + "\n"
        if digest(content.encode("utf-8")) != row["sha256"]:
            errors.append("RAG source hash mismatch for %s" % row["id"])
        if "<!-- chunk: %s -->" % row["id"] not in chunk_text:
            errors.append("RAG chunk content missing for %s" % row["id"])


def validate_manifest(errors: List[str]) -> None:
    path = ROOT / "dist" / "manifest.json"
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except Exception as error:
        errors.append("manifest is invalid: %s" % error)
        return
    for collection in ("canonical_inputs", "artifacts"):
        for relative, identity in manifest.get(collection, {}).items():
            try:
                target = build_kb._contained(ROOT / relative, ROOT)
            except (ValueError, OSError):
                errors.append("manifest path escapes repository: %s" % relative)
                continue
            if not target.is_file():
                errors.append("manifest %s missing: %s" % (collection, relative))
                continue
            payload = target.read_bytes()
            if identity != {"sha256": digest(payload), "bytes": len(payload)}:
                errors.append("manifest identity mismatch: %s" % relative)
    differences = build_kb.drift(build_kb.expected_artifacts())
    errors.extend("generator drift: %s" % item for item in differences)


def validate_graph(parsed: Dict[str, Any], errors: List[str]) -> None:
    graph = parsed.get("graph/graph.json", {}) or {}
    node_ids = {node.get("id") for node in graph.get("nodes", [])}
    for edge in graph.get("edges", []):
        if edge.get("source") not in node_ids or edge.get("target") not in node_ids:
            errors.append("graph edge has missing endpoint: %s" % edge.get("id"))


def main(argv: Iterable[str] = ()) -> int:
    if list(argv):
        print("validate_kb.py takes no arguments", file=sys.stderr)
        return 2
    errors: List[str] = []
    parsed = parse_structured(errors)
    validate_schemas(parsed, errors)
    validate_rules(parsed, errors)
    validate_rag(errors)
    validate_manifest(errors)
    validate_graph(parsed, errors)
    if errors:
        print("validation failed (%d errors):" % len(errors), file=sys.stderr)
        for error in errors:
            print("- " + error, file=sys.stderr)
        return 1
    print("validation passed: structured data, schemas, rules, RAG lineage, graph, and manifest are valid")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
