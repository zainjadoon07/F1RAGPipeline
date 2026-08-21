import os
import json
from pathlib import Path
from sentence_transformers import SentenceTransformer

DATA_DIR = Path("Data")
INPUT_FILE = DATA_DIR / "processed_chunks.json"
OUTPUT_FILE = DATA_DIR / "processed_embeddings.json"

def main():
    print(f"Checking for input file: {INPUT_FILE}")
    if not INPUT_FILE.exists():
        print(f"Error: {INPUT_FILE} not found. Please run chunking.py first.")
        return

    # 1. Load chunked documents
    print("Loading document chunks...")
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        chunks = json.load(f)
    print(f"Successfully loaded {len(chunks)} chunks.")

    # 2. Load model
    model_name = "all-MiniLM-L6-v2"
    print(f"Loading SentenceTransformer model: {model_name}...")
    model = SentenceTransformer(model_name)

    # 3. Generate embeddings
    print("Generating embeddings (this may take a few seconds)...")
    texts = [chunk["page_content"] for chunk in chunks]
    embeddings = model.encode(texts, show_progress_bar=True)
    print(f"Generated embeddings shape: {embeddings.shape}")

    # 4. Attach embeddings to chunks
    print("Combining embeddings with metadata...")
    processed_data = []
    for idx, chunk in enumerate(chunks):
        # Convert numpy array to list for JSON serialization
        chunk_embedding = embeddings[idx].tolist()
        
        # Build the final object
        processed_data.append({
            "id": chunk["id"],
            "page_content": chunk["page_content"],
            "metadata": chunk["metadata"],
            "embedding": chunk_embedding
        })

    # 5. Save to file
    print(f"Saving output to {OUTPUT_FILE}...")
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(processed_data, f, indent=4, ensure_ascii=False)
    
    file_size_mb = OUTPUT_FILE.stat().st_size / (1024 * 1024)
    print("Saving complete.")
    print(f"Total processed documents: {len(processed_data)}")
    print(f"Output file size: {file_size_mb:.2f} MB")

if __name__ == "__main__":
    main()