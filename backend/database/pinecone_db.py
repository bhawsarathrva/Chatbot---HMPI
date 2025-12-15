from pinecone import Pinecone, ServerlessSpec
from config import settings
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class PineconeDB:
    pc: Optional[Pinecone] = None
    index = None
    
    @classmethod
    async def connect_pinecone(cls):
        """Initialize Pinecone connection"""
        try:
            cls.pc = Pinecone(api_key=settings.PINECONE_API_KEY)
            
            # Create index if it doesn't exist
            existing_indexes = [index.name for index in cls.pc.list_indexes()]
            
            if settings.PINECONE_INDEX_NAME not in existing_indexes:
                cls.pc.create_index(
                    name=settings.PINECONE_INDEX_NAME,
                    dimension=settings.PINECONE_DIMENSION,
                    metric="cosine",
                    spec=ServerlessSpec(
                        cloud="aws",
                        region=settings.PINECONE_ENVIRONMENT
                    )
                )
                logger.info(f"✅ Created Pinecone index: {settings.PINECONE_INDEX_NAME}")
            
            cls.index = cls.pc.Index(settings.PINECONE_INDEX_NAME)
            logger.info(f"✅ Connected to Pinecone index: {settings.PINECONE_INDEX_NAME}")
            
        except Exception as e:
            logger.error(f"❌ Pinecone connection error: {e}")
            raise
    
    @classmethod
    def get_index(cls):
        """Get Pinecone index"""
        return cls.index
    
    @classmethod
    async def upsert_vectors(cls, vectors: List[Dict[str, Any]]) -> Dict:
        """
        Upsert vectors to Pinecone
        
        Args:
            vectors: List of dicts with 'id', 'values', and 'metadata'
        """
        try:
            response = cls.index.upsert(vectors=vectors)
            logger.info(f"✅ Upserted {len(vectors)} vectors to Pinecone")
            return response
        except Exception as e:
            logger.error(f"Error upserting vectors: {e}")
            raise
    
    @classmethod
    async def query_vectors(
        cls,
        query_vector: List[float],
        top_k: int = 5,
        filter_dict: Optional[Dict] = None,
        include_metadata: bool = True
    ) -> Dict:
        """
        Query similar vectors from Pinecone
        
        Args:
            query_vector: Query embedding vector
            top_k: Number of results to return
            filter_dict: Metadata filter
            include_metadata: Whether to include metadata
        """
        try:
            response = cls.index.query(
                vector=query_vector,
                top_k=top_k,
                filter=filter_dict,
                include_metadata=include_metadata
            )
            return response
        except Exception as e:
            logger.error(f"Error querying vectors: {e}")
            raise
    
    @classmethod
    async def delete_vectors(cls, ids: List[str]) -> Dict:
        """Delete vectors by IDs"""
        try:
            response = cls.index.delete(ids=ids)
            logger.info(f"✅ Deleted {len(ids)} vectors from Pinecone")
            return response
        except Exception as e:
            logger.error(f"Error deleting vectors: {e}")
            raise
    
    @classmethod
    async def get_index_stats(cls) -> Dict:
        """Get index statistics"""
        try:
            stats = cls.index.describe_index_stats()
            return stats
        except Exception as e:
            logger.error(f"Error getting index stats: {e}")
            raise

class PineconeOperations:
    """High-level operations for Pinecone"""
    
    @staticmethod
    async def add_knowledge_document(
        doc_id: str,
        embedding: List[float],
        text: str,
        category: str,
        source: str = "manual",
        additional_metadata: Dict = None
    ):
        """Add a knowledge document to Pinecone"""
        metadata = {
            "text": text,
            "category": category,
            "source": source,
            "timestamp": datetime.utcnow().isoformat(),
            **(additional_metadata or {})
        }
        
        vector = {
            "id": doc_id,
            "values": embedding,
            "metadata": metadata
        }
        
        await PineconeDB.upsert_vectors([vector])
    
    @staticmethod
    async def search_knowledge(
        query_embedding: List[float],
        category: Optional[str] = None,
        top_k: int = 5
    ) -> List[Dict]:
        """Search knowledge base"""
        filter_dict = {"category": category} if category else None
        
        response = await PineconeDB.query_vectors(
            query_vector=query_embedding,
            top_k=top_k,
            filter_dict=filter_dict
        )
        
        results = []
        if response and "matches" in response:
            for match in response["matches"]:
                results.append({
                    "id": match["id"],
                    "score": match["score"],
                    "text": match["metadata"].get("text", ""),
                    "category": match["metadata"].get("category", ""),
                    "source": match["metadata"].get("source", "")
                })
        
        return results
    
    @staticmethod
    async def bulk_add_documents(documents: List[Dict]):
        """
        Bulk add documents to Pinecone
        
        Args:
            documents: List of dicts with 'id', 'embedding', 'text', 'category', 'source'
        """
        vectors = []
        for doc in documents:
            vector = {
                "id": doc["id"],
                "values": doc["embedding"],
                "metadata": {
                    "text": doc["text"],
                    "category": doc.get("category", "general"),
                    "source": doc.get("source", "bulk_upload"),
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
            vectors.append(vector)
        
        # Upsert in batches of 100
        batch_size = 100
        for i in range(0, len(vectors), batch_size):
            batch = vectors[i:i + batch_size]
            await PineconeDB.upsert_vectors(batch)
            logger.info(f"Uploaded batch {i//batch_size + 1}")

# Initialize Pinecone
pinecone_db = PineconeDB()
pinecone_ops = PineconeOperations()
