import sys
import json
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

# Define file paths
INDEX_PATH = "Data/faiss_index.bin"
MAPPING_PATH = "Data/faiss_index_mapping.json"

# Load the same embedding model we used during indexing
print("Loading embedding model...")
model = SentenceTransformer("all-MiniLM-L6-v2")

# Load the FAISS index
print("Loading FAISS index...")
index = faiss.read_index(INDEX_PATH)

# Load the mapping metadata file
print("Loading metadata mapping...")
with open(MAPPING_PATH, "r", encoding="utf-8") as f:
    mapping = json.load(f)

def retrieve(query, k=3):
    """
    Search the FAISS index for the top 'k' chunks matching the query text.
    """
    # 1. Convert the query text into a vector embedding
    query_vector = model.encode([query])
    
    # 2. Format as float32 numpy array of shape (1, 384) for FAISS compatibility
    query_np = np.array(query_vector).astype("float32")
    
    # 3. Search the FAISS index
    # distances: distance values (L2 distance; lower distance means higher similarity)
    # indices: index locations of the closest vector matches
    distances, indices = index.search(query_np, k)
    
    results = []
    # 4. Extract matched text and metadata using the mapping index
    for rank, (dist, idx) in enumerate(zip(distances[0], indices[0])):
        if idx != -1:  # -1 represents no match found by FAISS
            match = mapping[idx]
            results.append({
                "rank": rank + 1,
                "distance": float(dist),
                "text": match["page_content"],
                "source": match["metadata"].get("source", "Unknown"),
                "page": match["metadata"].get("page", None)
            })
            
    return results

if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("      🏎️  F1 RAG SEARCH ENGINE (Interactive CLI) 🏎️")
    print("=" * 50)
    print("Type your question and press Enter.")
    print("Type 'exit' or 'quit' to close the program.\n")
    
    # Safely print results to prevent character encoding issues in Windows console
    terminal_encoding = sys.stdout.encoding or "utf-8"
    
    while True:
        try:
            query = input("\nEnter your query: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nExiting...")
            break
            
        if not query:
            continue
            
        if query.lower() in ("exit", "quit"):
            print("Exiting...")
            break
            
        print(f"\nSearching for: '{query}'...")
        matches = retrieve(query, k=3)
        print("-" * 50)
        
        if not matches:
            print("No matching results found.")
            continue
            
        for item in matches:
            print(f"Rank {item['rank']} | Distance: {item['distance']:.4f}")
            
            # Safely print file source
            safe_source = str(item['source']).encode(terminal_encoding, errors='replace').decode(terminal_encoding)
            page_info = f" (Page {item['page'] + 1})" if item['page'] is not None else ""
            print(f"Source: {safe_source}{page_info}")
            
            # Safely print text snippet
            snippet = item['text'].replace('\n', ' ')[:150] + "..."
            safe_snippet = snippet.encode(terminal_encoding, errors='replace').decode(terminal_encoding)
            print(f"Text: {safe_snippet}")
            print("-" * 50)
