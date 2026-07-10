# Trading-Agent-KB

Knowledge base for trading-agent research, rules, ontology, RAG assets, graph data, JSON exports, and validation tests.

This repository follows the architecture selected in the ChatGPT planning dialog: the original 9 markdown parts are preserved, then reorganized into a maintainable Knowledge Base v1 layout for Obsidian, GitHub, Hermes, and future agents.

## Current status

- Source parts copied to `source_parts/`.
- Domain knowledge seeded in `knowledge/`.
- Ontology seeds generated in `ontology/`.
- Agent rule seeds generated in `rules/`.
- JSON/graph/RAG/dist artifacts generated from the current source parts.

## Structure

- `source_parts/` — canonical imported source files: `Knowledge_Base_Part_01.md` … `Knowledge_Base_Part_09.md`.
- `knowledge/` — curated trading knowledge by domain.
- `ontology/` — entities, relations, and glossary definitions.
- `rules/` — machine-readable trading rules and rule-engine seeds.
- `rag/` — chunks, metadata, and prompts for retrieval-augmented generation.
- `graph/` — graph representations and exports.
- `json/` — JSON datasets and derived artifacts.
- `dist/` — assembled artifacts for agent consumption.
- `tests/` — validation tests for schemas, rules, and data quality.

## Generated artifacts

- `dist/knowledge_base.md`
- `dist/rag_chunks.md`
- `dist/patterns.json`
- `dist/rules.yaml`
- `dist/graph.json`

## Workflow

1. Edit source or curated files in Obsidian.
2. Keep atomic knowledge in domain folders instead of adding endless `Part_10`, `Part_11`, etc.
3. Rebuild generated artifacts with `python3 scripts/build_kb.py` when source parts change.
4. Commit and push via Git.
