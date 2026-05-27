import os
import fitz  # PyMuPDF
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from langchain_huggingface import HuggingFaceEmbeddings

# 1. Initialize a free, local text embedding model (runs completely locally in your workspace)
# This model converts words into a 384-dimensional number array representing their semantic meaning.
embeddings_model = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# 2. Spin up our in-memory local Qdrant Vector database instance
qdrant_client = QdrantClient(":memory:")
COLLECTION_NAME = "bank_compliance_docs"

# Re-create collection structured for our 384-dimensional embeddings
qdrant_client.recreate_collection(
    collection_name=COLLECTION_NAME,
    vectors_config=VectorParams(size=384, distance=Distance.COSINE),
)

def chunk_text(text: str, chunk_size: int = 500, chunk_overlap: int = 50) -> list:
    """Splits long banking documents into overlapping segments for accurate searching."""
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size - chunk_overlap):
        chunk = " ".join(words[i:i + chunk_size])
        if chunk.strip():
            chunks.append(chunk)
    return chunks

def index_pdf_document(file_path: str, session_id: str):
    """Parses PDF, breaks it into semantic chunks, generates vectors, and saves to Qdrant."""
    doc = fitz.open(file_path)
    point_counter = 1
    
    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        raw_text = page.get_text()
        
        # Break page text down into standard paragraphs/chunks
        chunks = chunk_text(raw_text)
        
        for chunk in chunks:
            # Generate the true numerical AI vector for this specific chunk
            vector = embeddings_model.embed_query(chunk)
            
            qdrant_client.upsert(
                collection_name=COLLECTION_NAME,
                points=[
                    PointStruct(
                        id=hash(f"{file_path}_{page_num}_{point_counter}") % 10000000, # Generate distinct integer ID
                        vector=vector,
                        payload={
                            "text": chunk, 
                            "session_id": session_id, 
                            "source": os.path.basename(file_path),
                            "page": page_num + 1
                        }
                    )
                ]
            )
            point_counter += 1

def search_documents(query: str, session_id: str) -> str:
    """Performs a semantic vector search inside Qdrant based on meaning, not just exact words."""
    # Convert incoming chat question into a search vector
    query_vector = embeddings_model.embed_query(query)
    
    # Query Qdrant for the closest semantic matches
    search_results = qdrant_client.search(
        collection_name=COLLECTION_NAME,
        query_vector=query_vector,
        limit=3  # Grab top 3 matching document excerpts
    )
    
    # Filter hits to ensure users only see documents from their active session
    matched_excerpts = []
    for hit in search_results:
        if hit.payload.get("session_id") == session_id:
            matched_excerpts.append(
                f"📄 [Source: {hit.payload['source']} (Pg. {hit.payload['page']})]\n{hit.payload['text']}"
            )
            
    if not matched_excerpts:
        return "No relevant context found in uploaded documents matching that inquiry."
        
    return "\n\n".join(matched_excerpts)