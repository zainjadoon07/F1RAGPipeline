import os
import json
import numpy as np
import faiss
from pathlib import Path

DATA_DIR = Path("Data")
INPUT_FILE = DATA_DIR / "processed_embeddings.json"
INDEX_FILE = DATA_DIR / "faiss_index.bin"
MAPPING_FILE = DATA_DIR / "faiss_index_mapping.json"

def main():
    print(f"Checking for input file: {INPUT_FILE}")
    if not INPUT_FILE.exists():
        print(f"Error: {INPUT_FILE} not found. Please run embedding.py first.")
        return

    # 1. Load data
    print("Loading processed embeddings...")
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    print(f"Successfully loaded {len(data)} items.")

    # 2. Extract embeddings and metadata
    embeddings = []
    mapping = []
    
    for idx, item in enumerate(data):
        embeddings.append(item["embedding"])
        # Map the FAISS index ID (which corresponds to list index) to chunk details
        mapping.append({
            "faiss_id": idx,
            "id": item["id"],
            "page_content": item["page_content"],
            "metadata": item["metadata"]
        })

    # Convert to float32 numpy array
    embeddings_np = np.array(embeddings).astype("float32")
    dimension = embeddings_np.shape[1]
    print(f"Embeddings shape: {embeddings_np.shape} (Dimension: {dimension})")

    # 3. Create FAISS Index
    print("Initializing FAISS IndexFlatL2...")
    index = faiss.IndexFlatL2(dimension)
    
    # 4. Add embeddings
    print("Adding vectors to index...")
    index.add(embeddings_np)
    print(f"Index size: {index.ntotal} vectors.")

    # 5. Save index and mapping
    print(f"Saving FAISS index to {INDEX_FILE}...")
    faiss.write_index(index, str(INDEX_FILE))
    
    print(f"Saving index-to-chunk mapping to {MAPPING_FILE}...")
    with open(MAPPING_FILE, "w", encoding="utf-8") as f:
        json.dump(mapping, f, indent=4, ensure_ascii=False)
        
    print("\n--- Indexing Complete ---")
    print(f"FAISS index file size: {INDEX_FILE.stat().st_size / 1024:.2f} KB")
    print(f"Mapping file size: {MAPPING_FILE.stat().st_size / 1024:.2f} KB")
    
    # 6. Sanity Check / Test Search
    print("\nRunning a quick verification search...")
    # Let's take the first embedding vector as a mock query
    mock_query = embeddings_np[0:1] # shape (1, 384)
    k = 3 # top-k matches
    
    distances, indices = index.search(mock_query, k)
    
    print(f"Mock query results for chunk ID {mapping[0]['id']}:")
    for rank, (dist, idx_val) in enumerate(zip(distances[0], indices[0])):
        match_chunk = mapping[idx_val]
        print(f"  Rank {rank+1}:")
        print(f"    FAISS ID: {idx_val}")
        print(f"    Chunk ID: {match_chunk['id']}")
        print(f"    Distance (L2): {dist:.4f}")
        import sys
        enc = sys.stdout.encoding or 'utf-8'
        source = match_chunk['metadata'].get('source', 'Unknown')
        safe_source = source.encode(enc, errors='replace').decode(enc)
        print(f"    Source: {safe_source}")
        snippet = match_chunk['page_content'].replace('\n', ' ')[:80] + '...'
        safe_snippet = snippet.encode(enc, errors='replace').decode(enc)
        print(f"    Snippet: {safe_snippet}")

if __name__ == "__main__":
    main()
