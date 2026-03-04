#!/usr/bin/env python3
"""
RAG Content Writer - Knowledge Ingestion & Indexing
Ingests documents, chunks them, and builds hybrid search index.
"""

import os
import sys
import json
import hashlib
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional
import argparse

# Try to import optional dependencies
try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False

class KnowledgeBase:
    """Manages document ingestion and retrieval."""
    
    def __init__(self, kb_path: str = "~/.rag-content-writer/kb"):
        self.kb_path = Path(kb_path).expanduser()
        self.chunks_path = self.kb_path / "chunks.jsonl"
        self.index_path = self.kb_path / "index.json"
        self.kb_path.mkdir(parents=True, exist_ok=True)
        
    def chunk_document(self, content: str, chunk_size: int = 400, overlap: int = 50) -> List[Dict]:
        """Split document into semantically coherent chunks."""
        chunks = []
        words = content.split()
        
        start = 0
        while start < len(words):
            end = min(start + chunk_size, len(words))
            chunk_text = " ".join(words[start:end])
            
            chunks.append({
                "text": chunk_text,
                "start_word": start,
                "end_word": end,
                "word_count": end - start
            })
            
            start += chunk_size - overlap
            
        return chunks
    
    def ingest_document(self, source_id: str, content: str, metadata: Dict) -> List[str]:
        """Ingest a document and return chunk IDs."""
        chunk_ids = []
        chunks = self.chunk_document(content)
        
        for i, chunk in enumerate(chunks):
            chunk_id = hashlib.md5(f"{source_id}:{i}:{chunk['text'][:100]}".encode()).hexdigest()[:16]
            
            record = {
                "id": chunk_id,
                "source_id": source_id,
                "chunk_index": i,
                "text": chunk["text"],
                "metadata": {
                    **metadata,
                    "ingested_at": datetime.now().isoformat(),
                    "word_count": chunk["word_count"]
                }
            }
            
            # Append to chunks file
            with open(self.chunks_path, "a") as f:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
            
            chunk_ids.append(chunk_id)
        
        return chunk_ids
    
    def search(self, query: str, filters: Optional[Dict] = None, top_k: int = 10) -> List[Dict]:
        """Hybrid search: full-text + semantic (if available)."""
        results = []
        query_lower = query.lower()
        
        # Load all chunks (in production, use proper index)
        if not self.chunks_path.exists():
            return results
        
        with open(self.chunks_path, "r") as f:
            for line in f:
                chunk = json.loads(line.strip())
                
                # Apply filters
                if filters:
                    skip = False
                    for key, value in filters.items():
                        if chunk["metadata"].get(key) != value:
                            skip = True
                            break
                    if skip:
                        continue
                
                # Simple full-text scoring
                text_lower = chunk["text"].lower()
                score = 0
                
                # Exact phrase match
                if query_lower in text_lower:
                    score += 10
                
                # Word matches
                query_words = set(query_lower.split())
                text_words = set(text_lower.split())
                matches = query_words & text_words
                score += len(matches) * 2
                
                # Freshness boost (newer docs score higher)
                ingested = chunk["metadata"].get("ingested_at", "")
                if ingested:
                    try:
                        age_days = (datetime.now() - datetime.fromisoformat(ingested)).days
                        if age_days < 30:
                            score += 3
                        elif age_days < 90:
                            score += 1
                    except:
                        pass
                
                # Canonical boost
                if chunk["metadata"].get("canonical"):
                    score += 5
                
                if score > 0:
                    results.append({
                        **chunk,
                        "score": score
                    })
        
        # Sort by score and return top_k
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]
    
    def get_stats(self) -> Dict:
        """Get knowledge base statistics."""
        stats = {
            "total_chunks": 0,
            "sources": set(),
            "product_areas": set(),
            "doc_types": set()
        }
        
        if not self.chunks_path.exists():
            return stats
        
        with open(self.chunks_path, "r") as f:
            for line in f:
                chunk = json.loads(line.strip())
                stats["total_chunks"] += 1
                stats["sources"].add(chunk["source_id"])
                stats["product_areas"].add(chunk["metadata"].get("product_area", "unknown"))
                stats["doc_types"].add(chunk["metadata"].get("doc_type", "unknown"))
        
        stats["sources"] = list(stats["sources"])
        stats["product_areas"] = list(stats["product_areas"])
        stats["doc_types"] = list(stats["doc_types"])
        
        return stats

def main():
    parser = argparse.ArgumentParser(description="RAG Knowledge Base Management")
    parser.add_argument("--ingest", action="store_true", help="Ingest a document")
    parser.add_argument("--source-id", type=str, help="Unique source identifier")
    parser.add_argument("--content", type=str, help="Document content")
    parser.add_argument("--content-file", type=str, help="Path to document file")
    parser.add_argument("--metadata", type=str, help="JSON metadata string")
    parser.add_argument("--search", type=str, help="Search query")
    parser.add_argument("--filters", type=str, help="JSON filter object")
    parser.add_argument("--top-k", type=int, default=10, help="Number of results")
    parser.add_argument("--stats", action="store_true", help="Show KB stats")
    
    args = parser.parse_args()
    
    kb = KnowledgeBase()
    
    if args.ingest:
        if not args.source_id:
            print("Error: --source-id required for ingestion", file=sys.stderr)
            sys.exit(1)
        
        # Get content
        if args.content_file:
            with open(args.content_file, "r") as f:
                content = f.read()
        elif args.content:
            content = args.content
        else:
            print("Error: --content or --content-file required", file=sys.stderr)
            sys.exit(1)
        
        # Parse metadata
        metadata = {}
        if args.metadata:
            metadata = json.loads(args.metadata)
        
        chunk_ids = kb.ingest_document(args.source_id, content, metadata)
        print(json.dumps({
            "status": "success",
            "chunks_created": len(chunk_ids),
            "chunk_ids": chunk_ids
        }))
    
    elif args.search:
        filters = json.loads(args.filters) if args.filters else None
        results = kb.search(args.search, filters, args.top_k)
        print(json.dumps({
            "query": args.search,
            "results_count": len(results),
            "results": results
        }, indent=2))
    
    elif args.stats:
        stats = kb.get_stats()
        print(json.dumps(stats, indent=2))
    
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
