import os
import json
from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

DATA_DIR = "Data"
OUTPUT_FILE = os.path.join(DATA_DIR, "processed_chunks.json")

def load_documents(data_dir):
    documents = []
    
    # Check if the directory exists
    if not os.path.exists(data_dir):
        print(f"Error: Data directory '{data_dir}' not found.")
        return documents
        
    for filename in os.listdir(data_dir):
        file_path = os.path.join(data_dir, filename)
        
        # Skip directories
        if os.path.isdir(file_path):
            continue
            
        ext = os.path.splitext(filename)[1].lower()
        
        print(f"Loading {filename}...")
        try:
            if ext == '.txt':
                loader = TextLoader(file_path, encoding='utf-8')
                loaded_docs = loader.load()
                # Mark as txt type in metadata
                for doc in loaded_docs:
                    doc.metadata["file_type"] = "txt"
                    doc.metadata["source"] = filename
                documents.extend(loaded_docs)
                
            elif ext == '.pdf':
                loader = PyPDFLoader(file_path)
                loaded_docs = loader.load()
                # PyPDFLoader automatically extracts page numbers into metadata
                for doc in loaded_docs:
                    doc.metadata["file_type"] = "pdf"
                    doc.metadata["source"] = filename
                documents.extend(loaded_docs)
            else:
                print(f"Skipping unsupported file type: {filename}")
        except Exception as e:
            print(f"Error loading {filename}: {e}")
            
    return documents

def split_documents(documents, chunk_size=1000, chunk_overlap=200):
    print(f"Splitting {len(documents)} document pages/sections into chunks...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        add_start_index=True, # Saves the character index where chunk starts
    )
    chunks = text_splitter.split_documents(documents)
    return chunks

def save_chunks(chunks, output_path):
    print(f"Saving {len(chunks)} chunks to {output_path}...")
    chunk_list = []
    for idx, chunk in enumerate(chunks):
        chunk_list.append({
            "id": idx,
            "page_content": chunk.page_content,
            "metadata": chunk.metadata
        })
        
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(chunk_list, f, indent=4, ensure_ascii=False)
    print("Saving complete.")

def print_statistics(chunks):
    total_chunks = len(chunks)
    if total_chunks == 0:
        print("No chunks generated.")
        return
        
    chunk_sizes = [len(chunk.page_content) for chunk in chunks]
    avg_size = sum(chunk_sizes) / total_chunks
    max_size = max(chunk_sizes)
    min_size = min(chunk_sizes)
    
    print("\n--- Chunking Statistics ---")
    print(f"Total Chunks Generated: {total_chunks}")
    print(f"Average Chunk Size (chars): {avg_size:.2f}")
    print(f"Max Chunk Size (chars): {max_size}")
    print(f"Min Chunk Size (chars): {min_size}")
    
    # Show distribution by source file
    source_distribution = {}
    for chunk in chunks:
        src = chunk.metadata.get("source", "Unknown")
        source_distribution[src] = source_distribution.get(src, 0) + 1
        
    print("\nChunks per source file:")
    for src, count in source_distribution.items():
        print(f"  - {src}: {count} chunks")
    print("---------------------------\n")

def main():
    # 1. Load documents
    raw_docs = load_documents(DATA_DIR)
    if not raw_docs:
        print("No documents were loaded. Exiting.")
        return
        
    # 2. Split documents
    chunks = split_documents(raw_docs)
    
    # 3. Print statistics
    print_statistics(chunks)
    
    # 4. Save to JSON
    save_chunks(chunks, OUTPUT_FILE)

if __name__ == "__main__":
    main()
