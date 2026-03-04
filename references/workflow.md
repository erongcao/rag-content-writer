# Writing Workflow Guide

## Overview

The RAG Content Writer uses a 6-step workflow to ensure grounded, cited content generation.

## Workflow Steps

### Step 1: Parse Brief

Transform user input into structured brief format.

**Input**: Free-form text or structured YAML
**Output**: Structured brief object
**Key Actions**:
- Extract topic, audience, content type
- Parse required/forbidden claims
- Set defaults for missing fields

### Step 2: Generate Retrieval Queries

Create 3-8 targeted queries from the brief.

**Query Types**:
1. **Base query** - Topic verbatim
2. **Expansion queries** - Topic + variations
3. **Claim queries** - Each required claim
4. **Synonym queries** - Alternative phrasings

**Example**:
```
Brief topic: "API Rate Limiting"
Queries:
- API rate limiting
- API rate limiting overview
- API rate limiting features
- API rate limiting best practices
- API rate limiting vs throttling
```

### Step 3: Retrieve & Build Context Packet

Execute queries and assemble structured context.

**Process**:
1. Run each query against knowledge base
2. Deduplicate results by chunk ID
3. Categorize chunks (facts, definitions, etc.)
4. Detect contradictions
5. Format as context packet

**Filters Applied**:
- Product area
- Doc type
- Audience
- Freshness (prefer newer)
- Canonical boost

### Step 4: Generate Outline

Create content structure before drafting.

**Outline Format**:
```json
[
  {
    "section": "Introduction",
    "points": ["Hook", "Context", "Thesis"],
    "sources": ["api-docs-v2.3"]
  },
  {
    "section": "What is Rate Limiting?",
    "points": ["Definition", "Why it matters"],
    "sources": ["glossary", "api-docs-v2.3"]
  }
]
```

### Step 5: Draft Content

Generate content using context packet.

**Prompt Structure**:
```
You are a technical writer creating {content_type} for {audience}.

BRIEF:
{brief}

CONTEXT PACKET:
{context_packet}

OUTLINE:
{outline}

Write the content following the outline. Every claim must be supported by a cited fact from the context packet. Use [Source: {source_id}] format for citations.

If a claim cannot be supported by the context, mark it as [ASSUMPTION] and list it in the "Open Questions" section.
```

### Step 6: Verify Claims

Self-check: Every claim must have citation support.

**Verification Rules**:
1. **Supported** - Claim has [Source: X] citation
2. **Assumption** - Claim is reasonable but lacks citation
3. **Unsupported** - Claim contradicts context or lacks support

**Output**:
```json
{
  "verified": false,
  "unsupported_claims": [
    {
      "claim": "API supports unlimited calls",
      "reason": "Contradicts context: limit is 1000/min"
    }
  ],
  "assumptions": [
    {
      "claim": "Most developers prefer REST",
      "note": "No source found, but widely accepted"
    }
  ]
}
```

## Claim-to-Citation Check

The most important step for reducing hallucinations.

**Process**:
1. Extract all claims from draft
2. Check for [Source: X] citations
3. Verify cited sources exist in context packet
4. Flag unsupported claims
5. Require revision if unsupported claims found

**Example**:

❌ Bad (no citation):
> Our API is the fastest on the market.

✅ Good (with citation):
> Our API offers 10x higher rate limits than competitors [Source: competitive-analysis].

## Handling Open Questions

When information is missing:

1. **Mark as [ASSUMPTION]** in content
2. **List in "Open Questions" section**
3. **Suggest sources to consult**

Example:
```markdown
## Open Questions

1. **Pricing for high-volume plans** - Context only covers standard plans
   Suggested sources: sales-deck, pricing-sheet

2. **Comparison with specific competitors** - Only generic comparison available
   Suggested sources: competitive-analysis-2024
```

## Revision Loop

If verification fails:

1. Review unsupported claims
2. Either:
   - Remove unsupported claim
   - Find supporting source and add citation
   - Mark as assumption with disclaimer
3. Re-run verification
4. Repeat until verified or explicitly accepted

## Quality Checklist

Before finalizing content:

- [ ] Every claim has citation or is marked as assumption
- [ ] Contradictions are surfaced and resolved
- [ ] Required claims from brief are included
- [ ] Forbidden claims from brief are absent
- [ ] Tone matches brief specification
- [ ] Word count is within target range
- [ ] Open questions are documented

## Parallel Generation (Optional)

For large batches, use parallel subagents:

```
Concurrent briefs: 4-8
Each brief runs full workflow independently
Collect results via TaskOutput
```

**When to use**:
- Batch content generation (10+ articles)
- Multiple content types from same brief
- A/B testing different approaches

**Default**: Sequential (one at a time) for stability
