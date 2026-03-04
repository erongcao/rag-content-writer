#!/usr/bin/env python3
"""
RAG Content Writer - Context Packet Builder
Builds structured context packets from retrieved chunks.
"""

import json
import argparse
from typing import List, Dict, Any
from datetime import datetime

class ContextPacketBuilder:
    """Builds structured context packets for writing tasks."""
    
    def __init__(self):
        self.packet = {
            "key_facts": [],
            "definitions": [],
            "positioning": [],
            "constraints": [],
            "examples": [],
            "contradictions": [],
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "sources_used": set()
            }
        }
    
    def add_chunk(self, chunk: Dict, category: str = "key_facts"):
        """Add a chunk to the appropriate section."""
        entry = {
            "text": chunk["text"],
            "source": chunk["source_id"],
            "chunk_id": chunk["id"],
            "metadata": chunk.get("metadata", {})
        }
        
        if category in self.packet:
            self.packet[category].append(entry)
        
        self.packet["metadata"]["sources_used"].add(chunk["source_id"])
    
    def detect_contradictions(self) -> List[Dict]:
        """Detect potential contradictions between chunks."""
        contradictions = []
        
        # Simple heuristic: look for negation patterns
        negation_words = ["not", "never", "no", "without", "except", "unless"]
        
        facts = self.packet["key_facts"]
        for i, fact1 in enumerate(facts):
            for fact2 in facts[i+1:]:
                # Check if same topic but different claims
                text1 = fact1["text"].lower()
                text2 = fact2["text"].lower()
                
                # Extract key terms (simple approach)
                words1 = set(text1.split()) - set(negation_words)
                words2 = set(text2.split()) - set(negation_words)
                
                overlap = words1 & words2
                if len(overlap) >= 3:  # Significant topic overlap
                    has_neg1 = any(w in text1 for w in negation_words)
                    has_neg2 = any(w in text2 for w in negation_words)
                    
                    if has_neg1 != has_neg2:  # One negated, one not
                        contradictions.append({
                            "type": "potential_contradiction",
                            "fact1": fact1,
                            "fact2": fact2,
                            "shared_terms": list(overlap)
                        })
        
        return contradictions
    
    def build_packet(self, chunks: List[Dict], brief: Dict) -> Dict:
        """Build complete context packet from chunks and brief."""
        # Categorize chunks based on content and brief requirements
        for chunk in chunks:
            text = chunk["text"].lower()
            metadata = chunk.get("metadata", {})
            
            # Determine category
            category = "key_facts"
            
            if any(w in text for w in ["definition", "means", "refers to", "is a"]):
                category = "definitions"
            elif any(w in text for w in ["differentiator", "advantage", "unique", "positioning"]):
                category = "positioning"
            elif any(w in text for w in ["limitation", "constraint", "warning", "legal", "must not"]):
                category = "constraints"
            elif any(w in text for w in ["example", "case study", "customer", "use case"]):
                category = "examples"
            
            self.add_chunk(chunk, category)
        
        # Detect contradictions
        self.packet["contradictions"] = self.detect_contradictions()
        
        # Convert set to list for JSON serialization
        self.packet["metadata"]["sources_used"] = list(self.packet["metadata"]["sources_used"])
        
        # Add brief info
        self.packet["brief_summary"] = {
            "topic": brief.get("topic", ""),
            "audience": brief.get("audience", ""),
            "content_type": brief.get("content_type", ""),
            "required_claims": brief.get("required_claims", []),
            "forbidden_claims": brief.get("forbidden_claims", [])
        }
        
        return self.packet
    
    def format_for_prompt(self, packet: Dict) -> str:
        """Format packet as string for LLM prompt injection."""
        sections = []
        
        sections.append("# Context Packet\n")
        
        # Key Facts
        if packet["key_facts"]:
            sections.append("## Key Facts")
            for fact in packet["key_facts"]:
                sections.append(f"- {fact['text']} [Source: {fact['source']}]")
            sections.append("")
        
        # Definitions
        if packet["definitions"]:
            sections.append("## Definitions & Terminology")
            for defn in packet["definitions"]:
                sections.append(f"- {defn['text']} [Source: {defn['source']}]")
            sections.append("")
        
        # Positioning
        if packet["positioning"]:
            sections.append("## Product Positioning & Differentiators")
            for pos in packet["positioning"]:
                sections.append(f"- {pos['text']} [Source: {pos['source']}]")
            sections.append("")
        
        # Constraints
        if packet["constraints"]:
            sections.append("## Constraints & Disclaimers")
            for constraint in packet["constraints"]:
                sections.append(f"- ⚠️ {constraint['text']} [Source: {constraint['source']}]")
            sections.append("")
        
        # Examples
        if packet["examples"]:
            sections.append("## Relevant Examples")
            for example in packet["examples"][:3]:  # Limit examples
                sections.append(f"- {example['text']} [Source: {example['source']}]")
            sections.append("")
        
        # Contradictions
        if packet["contradictions"]:
            sections.append("## ⚠️ Detected Contradictions")
            for contradiction in packet["contradictions"]:
                sections.append(f"- Potential conflict between sources:")
                sections.append(f"  - {contradiction['fact1']['source']}: {contradiction['fact1']['text'][:100]}...")
                sections.append(f"  - {contradiction['fact2']['source']}: {contradiction['fact2']['text'][:100]}...")
            sections.append("")
        
        # Sources summary
        sections.append("## Sources Used")
        for source in packet["metadata"]["sources_used"]:
            sections.append(f"- {source}")
        
        return "\n".join(sections)

def main():
    parser = argparse.ArgumentParser(description="Build context packet from retrieved chunks")
    parser.add_argument("--chunks", type=str, required=True, help="JSON array of chunks")
    parser.add_argument("--brief", type=str, required=True, help="JSON brief object")
    parser.add_argument("--format", choices=["json", "prompt"], default="json", 
                       help="Output format")
    
    args = parser.parse_args()
    
    chunks = json.loads(args.chunks)
    brief = json.loads(args.brief)
    
    builder = ContextPacketBuilder()
    packet = builder.build_packet(chunks, brief)
    
    if args.format == "prompt":
        print(builder.format_for_prompt(packet))
    else:
        print(json.dumps(packet, indent=2))

if __name__ == "__main__":
    main()
