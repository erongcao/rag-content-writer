# RAG Content Writer

RAG-based content writing with knowledge retrieval and claim verification.

## Overview

A two-layer system for grounded content generation:
- **Knowledge Layer**: Document ingestion, chunking, hybrid search
- **Writing Layer**: Brief parsing, context assembly, draft generation, claim verification

## Features

- 📚 **Knowledge Ingestion**: Import from docs, wiki, Notion, etc.
- 🔍 **Hybrid Search**: Full-text + metadata filters
- 📦 **Context Packets**: Structured, citation-ready knowledge
- ✍️ **Writing Workflow**: 6-step process with claim verification
- ✅ **Anti-Hallucination**: Every claim must be cited

## Quick Start

### 1. Ingest Knowledge

```bash
python3 scripts/kb_manager.py \
  --ingest \
  --source-id "api-docs-v2.3" \
  --content-file ./api-docs.md \
  --metadata '{"product_area": "api", "doc_type": "spec", "canonical": true}'
```

### 2. Run Writing Workflow

```bash
python3 scripts/workflow.py \
  --skill-dir . \
  --brief "Topic: API Rate Limiting
Audience: developers
Type: article

Must include:
- Rate limits prevent abuse
- Exponential backoff recommended" \
  --output result.json
```

## Architecture

```
┌─────────────────┐     ┌─────────────────┐
│  Brief Input    │────▶│  Parse Brief    │
└─────────────────┘     └────────┬────────┘
                                 │
                                 ▼
┌─────────────────┐     ┌─────────────────┐
│  Context Packet │◀────│ Generate Queries│
│  (cited facts)  │     └────────┬────────┘
└────────┬────────┘              │
         │                       ▼
         │              ┌─────────────────┐
         │              │  Hybrid Search  │
         │              │  (KB chunks)    │
         │              └─────────────────┘
         │
         ▼
┌─────────────────┐     ┌─────────────────┐
│  Draft Content  │────▶│ Verify Claims   │
│  (+ citations)  │     │ (anti-halluc)   │
└─────────────────┘     └─────────────────┘
```

## Documentation

- [Brief Format](references/brief-format.md)
- [Context Packet](references/context-packet.md)
- [Writing Workflow](references/workflow.md)

## Scripts

| Script | Purpose |
|--------|---------|
| `kb_manager.py` | Knowledge base ingestion & search |
| `build_context.py` | Assemble context packets |
| `workflow.py` | Full writing workflow orchestration |

## License

MIT
