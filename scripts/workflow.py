#!/usr/bin/env python3
"""
RAG Content Writer - Writing Workflow Orchestrator
Manages the complete writing workflow with claim verification.
"""

import json
import argparse
import subprocess
from typing import List, Dict, Any, Optional
from pathlib import Path

class WritingWorkflow:
    """Orchestrates the RAG-based writing workflow."""
    
    def __init__(self, skill_dir: str):
        self.skill_dir = Path(skill_dir)
        self.scripts_dir = self.skill_dir / "scripts"
    
    def parse_brief(self, brief_text: str) -> Dict:
        """Parse unstructured brief into structured format."""
        # This is a simplified parser - in production, use LLM
        lines = brief_text.strip().split('\n')
        
        brief = {
            "topic": "",
            "audience": "",
            "content_type": "article",
            "required_claims": [],
            "forbidden_claims": [],
            "preferred_sources": [],
            "freshness_days": 90,
            "tone": "professional",
            "word_count": 800
        }
        
        current_section = None
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Simple parsing heuristics
            if line.lower().startswith("topic:") or line.lower().startswith("主题:"):
                brief["topic"] = line.split(":", 1)[1].strip()
            elif line.lower().startswith("audience:") or line.lower().startswith("受众:"):
                brief["audience"] = line.split(":", 1)[1].strip()
            elif line.lower().startswith("type:") or line.lower().startswith("类型:"):
                brief["content_type"] = line.split(":", 1)[1].strip()
            elif "must include" in line.lower() or "必须包含" in line:
                current_section = "required"
            elif "must not" in line.lower() or "禁止" in line:
                current_section = "forbidden"
            elif current_section == "required" and line.startswith("-"):
                brief["required_claims"].append(line[1:].strip())
            elif current_section == "forbidden" and line.startswith("-"):
                brief["forbidden_claims"].append(line[1:].strip())
        
        return brief
    
    def generate_queries(self, brief: Dict) -> List[str]:
        """Generate targeted retrieval queries from brief."""
        queries = []
        topic = brief.get("topic", "")
        
        # Base query
        queries.append(topic)
        
        # Expand with variations
        queries.extend([
            f"{topic} overview",
            f"{topic} features",
            f"{topic} benefits",
            f"{topic} use cases",
            f"{topic} vs competitors"
        ])
        
        # Add required claims as queries
        for claim in brief.get("required_claims", []):
            queries.append(claim)
        
        return list(set(queries))[:8]  # Limit to 8 queries
    
    def retrieve_context(self, query: str, filters: Optional[Dict] = None, top_k: int = 5) -> List[Dict]:
        """Call kb_manager.py to retrieve chunks."""
        cmd = [
            "python3",
            str(self.scripts_dir / "kb_manager.py"),
            "--search", query,
            "--top-k", str(top_k)
        ]
        
        if filters:
            cmd.extend(["--filters", json.dumps(filters)])
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            data = json.loads(result.stdout)
            return data.get("results", [])
        except Exception as e:
            print(f"Retrieval error for query '{query}': {e}", file=sys.stderr)
            return []
    
    def build_context_packet(self, chunks: List[Dict], brief: Dict) -> str:
        """Call build_context.py to create context packet."""
        cmd = [
            "python3",
            str(self.scripts_dir / "build_context.py"),
            "--chunks", json.dumps(chunks),
            "--brief", json.dumps(brief),
            "--format", "prompt"
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return result.stdout
        except Exception as e:
            print(f"Context building error: {e}", file=sys.stderr)
            return ""
    
    def verify_claims(self, content: str, context_packet: str) -> Dict:
        """Verify that each claim is supported by cited facts."""
        # This would typically use LLM for verification
        # Simplified version here
        
        unsupported = []
        assumptions = []
        
        # Extract claims (sentences that make assertions)
        sentences = [s.strip() for s in content.split('.') if len(s.strip()) > 20]
        
        for sentence in sentences:
            # Check if sentence has citation indicator
            has_citation = '[' in sentence and ']' in sentence
            
            # Check if claim keywords appear in context
            claim_words = set(sentence.lower().split())
            context_words = set(context_packet.lower().split())
            overlap = claim_words & context_words
            
            if not has_citation and len(overlap) < 3:
                unsupported.append({
                    "claim": sentence,
                    "reason": "No citation and weak context support"
                })
            elif not has_citation:
                assumptions.append({
                    "claim": sentence,
                    "note": "Supported by context but lacks explicit citation"
                })
        
        return {
            "verified": len(unsupported) == 0,
            "unsupported_claims": unsupported,
            "assumptions": assumptions
        }
    
    def run_workflow(self, brief_text: str, skip_verification: bool = False) -> Dict:
        """Run complete writing workflow."""
        workflow_output = {
            "steps": [],
            "context_packet": "",
            "final_output": "",
            "verification": None
        }
        
        # Step 1: Parse brief
        brief = self.parse_brief(brief_text)
        workflow_output["steps"].append({
            "step": "parse_brief",
            "status": "complete",
            "brief": brief
        })
        
        # Step 2: Generate queries
        queries = self.generate_queries(brief)
        workflow_output["steps"].append({
            "step": "generate_queries",
            "status": "complete",
            "queries": queries
        })
        
        # Step 3: Retrieve context
        all_chunks = []
        for query in queries:
            chunks = self.retrieve_context(query, top_k=5)
            all_chunks.extend(chunks)
        
        # Deduplicate by ID
        seen_ids = set()
        unique_chunks = []
        for chunk in all_chunks:
            if chunk["id"] not in seen_ids:
                seen_ids.add(chunk["id"])
                unique_chunks.append(chunk)
        
        workflow_output["steps"].append({
            "step": "retrieve_context",
            "status": "complete",
            "chunks_retrieved": len(unique_chunks)
        })
        
        # Step 4: Build context packet
        context_packet = self.build_context_packet(unique_chunks, brief)
        workflow_output["context_packet"] = context_packet
        workflow_output["steps"].append({
            "step": "build_context_packet",
            "status": "complete"
        })
        
        # Step 5: Generate outline (placeholder - would use LLM)
        outline = self._generate_outline(brief, context_packet)
        workflow_output["steps"].append({
            "step": "generate_outline",
            "status": "complete",
            "outline": outline
        })
        
        # Step 6: Draft content (placeholder - would use LLM)
        draft = self._generate_draft(brief, outline, context_packet)
        workflow_output["final_output"] = draft
        workflow_output["steps"].append({
            "step": "draft_content",
            "status": "complete"
        })
        
        # Step 7: Verify claims
        if not skip_verification:
            verification = self.verify_claims(draft, context_packet)
            workflow_output["verification"] = verification
            workflow_output["steps"].append({
                "step": "verify_claims",
                "status": "complete",
                "verified": verification["verified"]
            })
        
        return workflow_output
    
    def _generate_outline(self, brief: Dict, context_packet: str) -> List[Dict]:
        """Generate content outline."""
        # Placeholder - in production, use LLM
        return [
            {"section": "Introduction", "points": ["Hook", "Context", "Thesis"]},
            {"section": "Main Content", "points": ["Key points from context"]},
            {"section": "Conclusion", "points": ["Summary", "Call to action"]}
        ]
    
    def _generate_draft(self, brief: Dict, outline: List[Dict], context_packet: str) -> str:
        """Generate content draft."""
        # Placeholder - in production, use LLM with context packet
        return f"""# {brief['topic']}

## Introduction
[Draft content based on context packet]

## Main Content
[Draft content with citations from context]

## Conclusion
[Summary and call to action]

---

**Sources:**
[Extracted from context packet]

**Open Questions:**
- [List any gaps identified during writing]
"""

def main():
    parser = argparse.ArgumentParser(description="RAG Content Writing Workflow")
    parser.add_argument("--brief", type=str, required=True, help="Brief text or file path")
    parser.add_argument("--brief-file", action="store_true", help="Treat --brief as file path")
    parser.add_argument("--skill-dir", type=str, required=True, help="Skill directory path")
    parser.add_argument("--skip-verification", action="store_true", help="Skip claim verification")
    parser.add_argument("--output", type=str, help="Output file path")
    
    args = parser.parse_args()
    
    # Load brief
    if args.brief_file:
        with open(args.brief, "r") as f:
            brief_text = f.read()
    else:
        brief_text = args.brief
    
    # Run workflow
    workflow = WritingWorkflow(args.skill_dir)
    result = workflow.run_workflow(brief_text, args.skip_verification)
    
    # Output
    output = json.dumps(result, indent=2)
    
    if args.output:
        with open(args.output, "w") as f:
            f.write(output)
        print(f"Workflow output saved to: {args.output}")
    else:
        print(output)

if __name__ == "__main__":
    main()
