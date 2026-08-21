import os
import boto3
from pathlib import Path
from fastapi import FastAPI, Query

# Download files from S3 if configured via environment variables
S3_BUCKET = os.getenv("S3_BUCKET")
if S3_BUCKET:
    print(f"Downloading index files from S3 bucket '{S3_BUCKET}'...")
    s3 = boto3.client("s3")
    
    # Ensure Data directory exists
    DATA_DIR = Path("Data")
    DATA_DIR.mkdir(exist_ok=True)
    
    # Download files
    s3.download_file(S3_BUCKET, "faiss_index.bin", str(DATA_DIR / "faiss_index.bin"))
    s3.download_file(S3_BUCKET, "faiss_index_mapping.json", str(DATA_DIR / "faiss_index_mapping.json"))
    print("S3 download complete.")
else:
    print("S3_BUCKET environment variable not set. Using local index files.")

# Import retrieve (which will load index.bin globally)
from retriever import retrieve

# Initialize FastAPI App
app = FastAPI(
    title="F1 RAG Search Engine API",
    description="A simple API to search the Formula 1 vector database using FAISS and SentenceTransformers",
    version="1.0.0"
)

@app.get("/")
def read_root():
    return {
        "status": "healthy",
        "message": "Welcome to the F1 RAG Search Engine API! Use the /search endpoint to query.",
        "usage": "/search?q=your+question&k=3"
    }

@app.get("/search")
def search(
    q: str = Query(..., description="The search query text"),
    k: int = Query(3, description="Number of matches to return")
):
    # Verify query isn't empty
    if not q.strip():
        return {"error": "Search query cannot be empty."}
        
    # Retrieve matching chunks using retriever.py logic
    results = retrieve(q, k=k)
    
    return {
        "query": q,
        "k": k,
        "results": results
    }
