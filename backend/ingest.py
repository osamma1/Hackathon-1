import os
import glob
from typing import List
from qdrant_client import QdrantClient
from qdrant_client.http import models
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv

load_dotenv("secrets.env")

# Configuration
DOCS_DIR = "../docs"
COLLECTION_NAME = "book_knowledge"
QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

def load_documents(docs_dir: str) -> List[dict]:
    documents = []
    # Recursively find all MD files
    files = glob.glob(os.path.join(docs_dir, "**/*.md"), recursive=True)
    files += glob.glob(os.path.join(docs_dir, "**/*.mdx"), recursive=True)
    
    print(f"Found {len(files)} documents.")
    
    for file_path in files:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            
            # Remove frontmatter
            if content.startswith("---"):
                parts = content.split("---", 2)
                if len(parts) >= 3:
                    content = parts[2]
            
            # Simple chunking
            chunk_size = 1000
            overlap = 100
            
            for i in range(0, len(content), chunk_size - overlap):
                chunk = content[i : i + chunk_size]
                if len(chunk) < 50:
                    continue
                    
                documents.append({
                    "text": chunk.strip(),
                    "source": os.path.basename(file_path),
                    "path": file_path
                })
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            
    return documents

def main():
    if not QDRANT_URL:
        print("Error: QDRANT_URL not set in secrets.env.")
        return

    print("Initializing Qdrant client...")
    try:
        client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
        # Test connection
        client.get_collections()
        print("Connected to Qdrant Cloud.")
    except Exception as e:
        print(f"Failed to connect to Qdrant: {e}")
        return
    
    print("Loading embedding model...")
    encoder = SentenceTransformer('all-MiniLM-L6-v2')
    
    print(f"Recreating collection '{COLLECTION_NAME}'...")
    client.recreate_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=models.VectorParams(
            size=384,
            distance=models.Distance.COSINE
        )
    )
    
    print("Loading and processing documents...")
    docs = load_documents(DOCS_DIR)
    
    if not docs:
        print("No documents found!")
        return
    
    print(f"Encoding {len(docs)} chunks...")
    vectors = encoder.encode([d["text"] for d in docs], show_progress_bar=True)
    
    print("Uploading to Qdrant...")
    
    batch_size = 100
    for i in range(0, len(docs), batch_size):
        batch_docs = docs[i : i + batch_size]
        batch_vectors = vectors[i : i + batch_size]
        
        client.upload_collection(
            collection_name=COLLECTION_NAME,
            vectors=[v.tolist() for v in batch_vectors],
            payloads=batch_docs,
            ids=None
        )
        print(f"Uploaded batch {i // batch_size + 1}")
        
    print("Ingestion complete!")

if __name__ == "__main__":
    main()
