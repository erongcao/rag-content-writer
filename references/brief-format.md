# Brief Format Specification

## Overview

A well-structured brief is essential for effective retrieval and content generation. This document defines the standard brief format for the RAG Content Writer.

## Brief Structure

### Required Fields

| Field | Type | Description |
|-------|------|-------------|
| `topic` | string | Main topic or subject of the content |
| `audience` | string | Target audience (e.g., "developers", "PMs", "executives") |
| `content_type` | string | Type of content: `article`, `blog`, `doc`, `faq`, `whitepaper` |

### Optional Fields

| Field | Type | Description |
|-------|------|-------------|
| `required_claims` | array | Statements that MUST be included in output |
| `forbidden_claims` | array | Statements that MUST NOT appear in output |
| `preferred_sources` | array | Source types to prioritize (`canonical`, `docs`, `blog`, `faq`) |
| `freshness_days` | number | Prefer sources newer than N days (default: 90) |
| `tone` | string | Writing tone: `professional`, `casual`, `technical`, `persuasive` |
| `word_count` | number | Target word count (default: 800) |
| `product_area` | string | Filter by product area/tag |

## Example Brief

```yaml
topic: "API Rate Limiting Best Practices"
audience: "developers"
content_type: "article"
required_claims:
  - "Rate limits prevent abuse and ensure fair usage"
  - "Exponential backoff is recommended for retries"
forbidden_claims:
  - "Rate limits can be bypassed"
  - "Unlimited API calls are available"
preferred_sources:
  - "canonical"
  - "docs"
freshness_days: 60
tone: "technical"
word_count: 1200
product_area: "api-platform"
```

## Text Format (Simplified)

For quick use, briefs can also be written as plain text:

```
Topic: API Rate Limiting Best Practices
Audience: developers
Type: article
Tone: technical
Word count: 1200

Must include:
- Rate limits prevent abuse and ensure fair usage
- Exponential backoff is recommended for retries

Must not include:
- Rate limits can be bypassed
- Unlimited API calls are available
```

## Retrieval-Friendly Brief Design

### Topic Tags / Product Areas

Use consistent tags for filtering:
- `api-platform`
- `data-engineering`
- `security`
- `billing`
- `analytics`

### Required Claims Format

Write required claims as complete, verifiable statements:

✅ Good:
- "The API supports up to 1000 requests per minute"
- "OAuth 2.0 is required for all API calls"

❌ Bad:
- "API limits"
- "Authentication stuff"

### Forbidden Claims Format

Be explicit about what must not be said:

✅ Good:
- "Do not mention beta features as generally available"
- "Avoid promising specific release dates"

❌ Bad:
- "Don't be misleading"
- "No false promises"

## Brief-to-Query Translation

The system automatically generates retrieval queries from briefs:

1. **Base query**: Topic verbatim
2. **Expansion queries**: Topic + variations (overview, features, benefits, use cases)
3. **Claim queries**: Each required claim becomes a query
4. **Synonym queries**: Generated for key terms

## Validation Checklist

Before submitting a brief, verify:

- [ ] Topic is specific and clear
- [ ] Audience is defined
- [ ] Required claims are verifiable statements
- [ ] Forbidden claims are explicit prohibitions
- [ ] Source preferences align with content needs
- [ ] Freshness requirement matches topic volatility
