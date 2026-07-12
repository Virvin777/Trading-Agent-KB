"""Tests for deterministic generated artifacts, provenance, and offline validation."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys

import yaml

ROOT = Path(__file__).parents[1]
BUILD = ROOT / "scripts" / "build_kb.py"
VALIDATE = ROOT / "scripts" / "validate_kb.py"


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, *args], cwd=ROOT, text=True, capture_output=True, check=False
    )


def test_build_is_deterministic_and_check_is_read_only():
    assert run(str(BUILD)).returncode == 0
    first = (ROOT / "dist" / "manifest.json").read_bytes()
    assert run(str(BUILD)).returncode == 0
    assert (ROOT / "dist" / "manifest.json").read_bytes() == first
    before = {p: p.stat().st_mtime_ns for p in ROOT.rglob("*") if p.is_file()}
    result = run(str(BUILD), "--check")
    assert result.returncode == 0, result.stderr
    assert {p: p.stat().st_mtime_ns for p in before} == before


def test_check_detects_drift_without_repairing_it():
    target = ROOT / "dist" / "graph.json"
    original = target.read_bytes()
    try:
        target.write_bytes(original + b"\n")
        drifted = target.read_bytes()
        result = run(str(BUILD), "--check")
        assert result.returncode == 1
        assert "drifted: dist/graph.json" in result.stderr
        assert target.read_bytes() == drifted
    finally:
        target.write_bytes(original)


def test_all_declared_artifacts_are_manifested_and_current():
    manifest = json.loads((ROOT / "dist" / "manifest.json").read_text(encoding="utf-8"))
    required = {
        "dist/knowledge_base.md", "dist/rules.yaml", "dist/rag_chunks.md",
        "rag/chunks/chunks.md", "rag/metadata/chunks.jsonl",
        "graph/nodes.json", "graph/edges.json", "graph/graph.json",
        "graph/trading_knowledge_graph.md", "dist/graph.json",
        "json/rules.json", "json/ontology_entities.json",
        "json/patterns.json", "dist/patterns.json",
    }
    assert required <= set(manifest["artifacts"])
    for relative, expected in manifest["artifacts"].items():
        payload = (ROOT / relative).read_bytes()
        assert hashlib.sha256(payload).hexdigest() == expected["sha256"]
        assert len(payload) == expected["bytes"]


def test_knowledge_and_rag_lineage_use_curated_sources():
    combined = (ROOT / "dist" / "knowledge_base.md").read_text(encoding="utf-8")
    assert "<!-- source: knowledge/" in combined
    assert "source_parts/" not in combined
    chunk_text = (ROOT / "rag" / "chunks" / "chunks.md").read_text(encoding="utf-8")
    metadata = [json.loads(line) for line in (ROOT / "rag" / "metadata" / "chunks.jsonl").read_text().splitlines()]
    assert metadata
    assert [row["id"] for row in metadata] == sorted(row["id"] for row in metadata)
    for row in metadata:
        assert set(row) == {"id", "source_path", "section", "line_start", "line_end", "version", "sha256"}
        assert row["source_path"].startswith("knowledge/")
        assert row["line_start"] <= row["line_end"]
        assert f'<!-- chunk: {row["id"]} -->' in chunk_text
        source_lines = (ROOT / row["source_path"]).read_text(encoding="utf-8").splitlines()
        content = "\n".join(source_lines[row["line_start"] - 1:row["line_end"]]).strip() + "\n"
        assert hashlib.sha256(content.encode()).hexdigest() == row["sha256"]


def test_rules_bundle_has_stable_source_identity():
    bundle = yaml.safe_load((ROOT / "dist" / "rules.yaml").read_text(encoding="utf-8"))
    assert bundle["schema_version"] == "2.0.0"
    paths = [item["source_path"] for item in bundle["documents"]]
    assert paths == sorted(paths)
    assert paths == [p.relative_to(ROOT).as_posix() for p in sorted((ROOT / "rules" / "v2").glob("*.yaml"))]


def test_offline_validator_accepts_generated_repository():
    result = run(str(VALIDATE))
    assert result.returncode == 0, result.stdout + result.stderr
    assert "validation passed" in result.stdout.lower()
