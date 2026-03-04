# Context Packet Format

## Overview

The context packet is the bridge between retrieved knowledge and content generation. It transforms raw chunks into a structured, citation-ready format.

## Packet Structure

```json
{
  "key_facts": [...],
  "definitions": [...],
  "positioning": [...],
  "constraints": [...],
  "examples": [...],
  "contradictions": [...],
  "metadata": {...},
  "brief_summary": {...}
}
```

## Sections

### 1. Key Facts

Core factual information about the topic.

```json
{
  "text": "The API supports 1000 requests per minute per API key",
  "source": "api-docs-v2.3",
  "chunk_id": "a1b2c3d4",
  "metadata": {
    "doc_type": "spec",
    "updated_at": "2024-01-15",
    "canonical": true
  }
}
```

### 2. Definitions & Terminology

Canonical phrasing for terms and concepts.

```json
{
  "text": "Rate limiting is a strategy for limiting network traffic",
  "source": "glossary",
  "chunk_id": "e5f6g7h8",
  "metadata": {
    "doc_type": "glossary",
    "term": "rate limiting"
  }
}
```

### 3. Product Positioning

Differentiators and value propositions.

```json
{
  "text": "Our API offers 10x higher rate limits than competitors",
  "source": "competitive-analysis",
  "chunk_id": "i9j0k1l2",
  "metadata": {
    "doc_type": "internal",
    "audience": "sales"
  }
}
```

### 4. Constraints & Disclaimers

Legal, pricing, and availability constraints.

```json
{
  "text": "Enterprise plans only; subject to fair use policy",
  "source": "pricing-faq",
  "chunk_id": "m3n4o5p6",
  "metadata": {
    "doc_type": "faq",
    "category": "legal"
  }
}
```

### 5. Relevant Examples

Case studies, use cases, and customer examples.

```json
{
  "text": "Acme Corp reduced API errors by 80% using exponential backoff",
  "source": "case-study-acme",
  "chunk_id": "q7r8s9t0",
  "metadata": {
    "doc_type": "case-study",
    "customer": "Acme Corp"
  }
}
```

### 6. Contradictions

Detected conflicts between sources.

```json
{
  "type": "potential_contradiction",
  "fact1": {...},
  "fact2": {...},
  "shared_terms": ["rate limit", "enterprise"]
}
```

## Metadata

```json
{
  "generated_at": "2024-03-04T10:30:00Z",
  "sources_used": ["api-docs-v2.3", "pricing-faq", "case-study-acme"],
  "total_chunks": 15,
  "chunks_per_category": {
    "key_facts": 8,
    "definitions": 2,
    "positioning": 1,
    "constraints": 2,
    "examples": 2
  }
}
```

## Prompt Injection Format

When injecting into LLM prompts:

```markdown
# Context Packet

## Key Facts
- The API supports 1000 requests per minute per API key [Source: api-docs-v2.3]
- OAuth 2.0 is required for all API calls [Source: api-docs-v2.3]

## Definitions & Terminology
- Rate limiting is a strategy for limiting network traffic [Source: glossary]

## Product Positioning
- Our API offers 10x higher rate limits than competitors [Source: competitive-analysis]

## Constraints & Disclaimers
- ⚠️ Enterprise plans only; subject to fair use policy [Source: pricing-faq]

## Relevant Examples
- Acme Corp reduced API errors by 80% using exponential backoff [Source: case-study-acme]

## ⚠️ Detected Contradictions
- Potential conflict between sources:
  - api-docs-v2.3: Rate limits are hard caps...
  - pricing-faq: Rate limits may be adjusted...

## Sources Used
- api-docs-v2.3
- pricing-faq
- case-study-acme
```

## Citation Format

Use `[Source: {source_id}]` inline with claims.

Example:
> Our API supports up to 1000 requests per minute [Source: api-docs-v2.3], which is 10x higher than competitors [Source: competitive-analysis].

## Contradiction Handling

When contradictions are detected:

1. **Flag in context packet** - Writer sees the conflict
2. **Prefer canonical sources** - Use `canonical: true` metadata
3. **Prefer fresher sources** - Use `updated_at` timestamp
4. **Ask for clarification** - If contradiction cannot be resolved

## Best Practices

1. **Cite everything** - Every claim must have a source
2. **Surface contradictions** - Don't hide conflicting information
3. **Prioritize canonical** - Mark source-of-truth documents
4. **Include freshness** - Show when information was last updated
5. **Limit examples** - Cap at 3 most relevant examples
