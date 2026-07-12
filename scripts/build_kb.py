#!/usr/bin/env python3
"""Deterministically build every derived Trading-Agent-KB v2 artifact.

Only curated ``knowledge/``, normative ``rules/v2/``, schemas, and ontology
seeds are inputs.  ``source_parts/`` is deliberately never read by this file.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from typing import Any, Dict, Iterable, List, Tuple

import yaml

ROOT = Path(__file__).resolve().parents[1]
GENERATOR_VERSION = "2.0.0"
HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
WIKILINK = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]")


class StableDumper(yaml.SafeDumper):
    """Safe YAML dumper without aliases, which obscure standalone documents."""

    def ignore_aliases(self, data: Any) -> bool:
        return True


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def json_bytes(value: Any) -> bytes:
    return (json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8")


def yaml_bytes(value: Any) -> bytes:
    text = yaml.dump(
        value, Dumper=StableDumper, allow_unicode=True, sort_keys=False,
        default_flow_style=False, width=1000,
    )
    return text.encode("utf-8")


def slug(value: str) -> str:
    value = value.casefold().strip()
    value = re.sub(r"[^\w]+", "-", value, flags=re.UNICODE).strip("-")
    return value or "section"


def _contained(path: Path, base: Path) -> Path:
    """Return a resolved path only when it is contained by base (symlinks included)."""
    resolved_base = base.resolve()
    resolved = path.resolve()
    try:
        resolved.relative_to(resolved_base)
    except ValueError as error:
        raise ValueError(f"path escapes canonical root: {path}") from error
    return resolved


def canonical_files() -> List[Path]:
    files = list((ROOT / "knowledge").rglob("*.md"))
    files += list((ROOT / "rules" / "v2").glob("*.yaml"))
    files += list((ROOT / "schemas").glob("*.json"))
    files += list((ROOT / "ontology").glob("*.yaml"))
    for path in files:
        _contained(path, ROOT)
    return sorted(files, key=lambda p: p.relative_to(ROOT).as_posix())


def knowledge_files() -> List[Path]:
    paths = list((ROOT / "knowledge").rglob("*.md"))
    for path in paths:
        _contained(path, ROOT / "knowledge")
    return sorted(paths, key=lambda p: p.relative_to(ROOT).as_posix())


def sections(path: Path) -> List[Dict[str, Any]]:
    """Return heading-delimited, exact source ranges with breadcrumb titles."""
    lines = path.read_text(encoding="utf-8").splitlines()
    starts = [i for i, line in enumerate(lines) if HEADING.match(line)]
    if not starts or starts[0] != 0:
        starts.insert(0, 0)
    result: List[Dict[str, Any]] = []
    stack: List[Tuple[int, str]] = []
    relative = path.relative_to(ROOT).as_posix()
    for index, start in enumerate(starts):
        end = starts[index + 1] - 1 if index + 1 < len(starts) else len(lines) - 1
        if end < start or not "\n".join(lines[start:end + 1]).strip():
            continue
        match = HEADING.match(lines[start]) if lines else None
        if match:
            level, title = len(match.group(1)), match.group(2).strip()
            stack = [(n, text) for n, text in stack if n < level]
            stack.append((level, title))
            section = " > ".join(text for _, text in stack)
        else:
            title = path.stem
            section = title
        content = "\n".join(lines[start:end + 1]).strip() + "\n"
        identity = "%s:%d:%s" % (relative, start + 1, section)
        chunk_id = "%s--l%d--%s" % (slug(relative[:-3]), start + 1, sha256(identity.encode("utf-8"))[:12])
        result.append({
            "id": chunk_id,
            "source_path": relative,
            "section": section,
            "line_start": start + 1,
            "line_end": end + 1,
            "version": GENERATOR_VERSION,
            "sha256": sha256(content.encode("utf-8")),
            "content": content,
            "title": title,
            "level": len(match.group(1)) if match else 1,
        })
    return result


def load_yaml(path: Path) -> Any:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def build_rules() -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    documents = []
    for path in sorted((ROOT / "rules" / "v2").glob("*.yaml")):
        raw = path.read_bytes()
        documents.append({
            "source_path": path.relative_to(ROOT).as_posix(),
            "sha256": sha256(raw),
            "content": yaml.safe_load(raw),
        })
    bundle = {"schema_version": GENERATOR_VERSION, "documents": documents}
    return bundle, documents


def ontology_entities() -> List[Dict[str, Any]]:
    data = load_yaml(ROOT / "ontology" / "entities.yaml") or {}
    return sorted(data.get("entities", []), key=lambda row: str(row.get("id", "")))


def graph_data(all_sections: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    nodes: List[Dict[str, Any]] = []
    edges: List[Dict[str, Any]] = []
    labels: Dict[str, List[str]] = {}
    by_source: Dict[str, List[Tuple[int, int, str]]] = {}
    for chunk in all_sections:
        node_id = "section:" + chunk["id"]
        node = {
            "id": node_id, "label": chunk["title"], "type": "section",
            "source_path": chunk["source_path"], "line": chunk["line_start"],
        }
        nodes.append(node)
        labels.setdefault(slug(chunk["title"]), []).append(node_id)
        stack = by_source.setdefault(chunk["source_path"], [])
        while stack and stack[-1][0] >= chunk["level"]:
            stack.pop()
        if stack:
            edges.append({
                "id": "contains:%s:%s" % (stack[-1][2], node_id),
                "source": stack[-1][2], "target": node_id, "type": "contains",
            })
        stack.append((chunk["level"], chunk["line_start"], node_id))

    node_ids = {node["id"] for node in nodes}
    for chunk in all_sections:
        source_id = "section:" + chunk["id"]
        for target_label in sorted(set(WIKILINK.findall(chunk["content"])), key=str.casefold):
            matches = labels.get(slug(target_label), [])
            if len(matches) == 1 and matches[0] != source_id:
                target_id = matches[0]
                edge_id = "wikilink:%s:%s" % (source_id, target_id)
                edges.append({"id": edge_id, "source": source_id, "target": target_id, "type": "wikilink"})
    assert all(edge["source"] in node_ids and edge["target"] in node_ids for edge in edges)
    nodes.sort(key=lambda row: row["id"])
    unique_edges = {edge["id"]: edge for edge in edges}
    return nodes, [unique_edges[key] for key in sorted(unique_edges)]


def expected_artifacts() -> Dict[str, bytes]:
    knowledge = knowledge_files()
    if not knowledge:
        raise ValueError("No curated knowledge/**/*.md files found")

    combined = [
        "# Trading Agent Knowledge Base v2", "",
        "Generated deterministically from curated `knowledge/**/*.md`. Do not edit this file.", "",
    ]
    all_sections: List[Dict[str, Any]] = []
    for path in knowledge:
        relative = path.relative_to(ROOT).as_posix()
        combined.extend(["<!-- source: %s -->" % relative, path.read_text(encoding="utf-8").strip(), "", "---", ""])
        all_sections.extend(sections(path))
    knowledge_payload = ("\n".join(combined).rstrip() + "\n").encode("utf-8")

    chunks = sorted(all_sections, key=lambda row: row["id"])
    chunk_markdown = ["# Trading-Agent-KB v2 semantic chunks", "", "Generated; do not edit.", ""]
    metadata_lines = []
    for chunk in chunks:
        chunk_markdown.extend([
            "<!-- chunk: %s -->" % chunk["id"],
            "<!-- source: %s#L%d-L%d -->" % (chunk["source_path"], chunk["line_start"], chunk["line_end"]),
            chunk["content"].rstrip(), "", "---", "",
        ])
        metadata = {key: chunk[key] for key in (
            "id", "source_path", "section", "line_start", "line_end", "version", "sha256"
        )}
        metadata_lines.append(json.dumps(metadata, ensure_ascii=False, sort_keys=True))
    chunk_payload = ("\n".join(chunk_markdown).rstrip() + "\n").encode("utf-8")
    metadata_payload = ("\n".join(metadata_lines) + "\n").encode("utf-8")

    rules, _ = build_rules()
    nodes, edges = graph_data(all_sections)
    graph = {"schema_version": GENERATOR_VERSION, "nodes": nodes, "edges": edges}
    graph_md = ["# Trading-Agent-KB v2 knowledge graph", "", "Generated from curated headings and unambiguous wikilinks.", "", "## Nodes", ""]
    graph_md.extend("- `%s` — %s (`%s:%s`)" % (n["id"], n["label"], n["source_path"], n["line"]) for n in nodes)
    graph_md.extend(["", "## Edges", ""])
    graph_md.extend("- `%s` -[%s]-> `%s`" % (e["source"], e["type"], e["target"]) for e in edges)
    graph_md_payload = ("\n".join(graph_md).rstrip() + "\n").encode("utf-8")

    entities = ontology_entities()
    entity_export = {"entities": entities}
    patterns = {"patterns": [row for row in entities if row.get("type") == "pattern"]}
    outputs: Dict[str, bytes] = {
        "dist/knowledge_base.md": knowledge_payload,
        "dist/rules.yaml": yaml_bytes(rules),
        "dist/rag_chunks.md": chunk_payload,
        "rag/chunks/chunks.md": chunk_payload,
        "rag/metadata/chunks.jsonl": metadata_payload,
        "graph/nodes.json": json_bytes({"nodes": nodes}),
        "graph/edges.json": json_bytes({"edges": edges}),
        "graph/graph.json": json_bytes(graph),
        "graph/trading_knowledge_graph.md": graph_md_payload,
        "dist/graph.json": json_bytes(graph),
        "json/rules.json": json_bytes(rules),
        "json/ontology_entities.json": json_bytes(entity_export),
        "json/patterns.json": json_bytes(patterns),
        "dist/patterns.json": json_bytes(patterns),
    }
    inputs = {}
    for path in canonical_files():
        raw = path.read_bytes()
        inputs[path.relative_to(ROOT).as_posix()] = {"sha256": sha256(raw), "bytes": len(raw)}
    artifacts = {path: {"sha256": sha256(data), "bytes": len(data)} for path, data in sorted(outputs.items())}
    manifest = {
        "schema_version": GENERATOR_VERSION,
        "generator": "scripts/build_kb.py",
        "canonical_inputs": inputs,
        "artifacts": artifacts,
    }
    outputs["dist/manifest.json"] = json_bytes(manifest)
    return dict(sorted(outputs.items()))


def drift(outputs: Dict[str, bytes]) -> List[str]:
    differences = []
    for relative, expected in outputs.items():
        path = ROOT / relative
        if not path.is_file():
            differences.append("missing: %s" % relative)
        elif path.read_bytes() != expected:
            differences.append("drifted: %s" % relative)
    return differences


def atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=".%s." % path.name, dir=str(path.parent))
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, str(path))
        # Persist the rename itself, not only temporary-file contents.
        directory_fd = os.open(str(path.parent), os.O_RDONLY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def main(argv: Iterable[str] = ()) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail on drift without writing")
    args = parser.parse_args(list(argv))
    try:
        outputs = expected_artifacts()
    except Exception as error:
        print("build failed: %s" % error, file=sys.stderr)
        return 2
    differences = drift(outputs)
    if args.check:
        if differences:
            print("generated artifact drift:\n- " + "\n- ".join(differences), file=sys.stderr)
            return 1
        print("generated artifacts are current (%d files)" % len(outputs))
        return 0
    # The manifest is the durable commit marker and is always replaced last.
    order = [key for key in outputs if key != "dist/manifest.json"] + ["dist/manifest.json"]
    for relative in order:
        payload = outputs[relative]
        target = _contained(ROOT / relative, ROOT)
        if not target.is_file() or target.read_bytes() != payload:
            atomic_write(target, payload)
    print("built %d deterministic artifacts from %d canonical inputs" % (len(outputs), len(canonical_files())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
