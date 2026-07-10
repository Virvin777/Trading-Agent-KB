#!/usr/bin/env python3
"""Rebuild generated Trading-Agent-KB combined markdown from source_parts."""
from pathlib import Path
root = Path(__file__).resolve().parents[1]
parts = sorted((root / "source_parts").glob("Knowledge_Base_Part_*.md"))
if not parts:
    raise SystemExit("No source_parts/Knowledge_Base_Part_*.md files found")
(root / "dist").mkdir(exist_ok=True)
combined = ["# Trading Agent Knowledge Base v1", "", "Generated from source_parts.", ""]
for p in parts:
    combined += [f"<!-- source: {p.name} -->", p.read_text(encoding="utf-8").strip(), "", "---", ""]
(root / "dist" / "knowledge_base.md").write_text("\n".join(combined).strip()+"\n", encoding="utf-8")
print(f"rebuilt dist/knowledge_base.md from {len(parts)} source files")
