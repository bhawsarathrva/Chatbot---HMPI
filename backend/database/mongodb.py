from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import ASCENDING, DESCENDING
from config import settings
from typing import Optional, Dict, List, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class MongoDB:
    client: Optional[AsyncIOMotorClient] = None
    db = None
    
    @classmethod
    async def connect_db(cls):
        """Connect to MongoDB"""
        try:
            cls.client = AsyncIOMotorClient(settings.MONGODB_URI)
            cls.db = cls.client[settings.MONGODB_DB_NAME]
            
            # Create indexes
            await cls.create_indexes()
            
            logger.info(f"✅ Connected to MongoDB: {settings.MONGODB_DB_NAME}")
        except Exception as e:
            logger.error(f"❌ MongoDB connection error: {e}")
            raise
    
    @classmethod
    async def close_db(cls):
        """Close MongoDB connection"""
        if cls.client:
            cls.client.close()
            logger.info("MongoDB connection closed")
    
    @classmethod
    async def create_indexes(cls):
        """Create database indexes for optimization"""
        try:
            # Raw samples indexes
            await cls.db.raw_samples.create_index([("sample_id", ASCENDING)], unique=True)
            await cls.db.raw_samples.create_index([("location_name", ASCENDING)])
            await cls.db.raw_samples.create_index([("sample_date", DESCENDING)])
            await cls.db.raw_samples.create_index([("latitude", ASCENDING), ("longitude", ASCENDING)])
            
            # Processed results indexes
            await cls.db.processed_results.create_index([("sample_id", ASCENDING)])
            await cls.db.processed_results.create_index([("location_name", ASCENDING)])
            await cls.db.processed_results.create_index([("hmpi.classification", ASCENDING)])
            await cls.db.processed_results.create_index([("risk_level", ASCENDING)])
            
            # Locations indexes
            await cls.db.locations.create_index([("location_name", ASCENDING)], unique=True)
            await cls.db.locations.create_index([("average_hmpi", DESCENDING)])
            
            # Chat history indexes
            await cls.db.chat_history.create_index([("session_id", ASCENDING)])
            await cls.db.chat_history.create_index([("created_at", DESCENDING)])
            
            logger.info("✅ Database indexes created")
        except Exception as e:
            logger.error(f"Error creating indexes: {e}")
    
    @classmethod
    def get_db(cls):
        """Get database instance"""
        return cls.db

# Database operations
class DatabaseOperations:
    
    @staticmethod
    async def insert_raw_sample(sample_data: Dict) -> str:
        """Insert raw sample data"""
        db = MongoDB.get_db()
        result = await db.raw_samples.insert_one(sample_data)
        return str(result.inserted_id)
    
    @staticmethod
    async def insert_processed_result(result_data: Dict) -> str:
        """Insert processed HMPI result"""
        db = MongoDB.get_db()
        result = await db.processed_results.insert_one(result_data)
        return str(result.inserted_id)
    
    @staticmethod
    async def get_samples_by_location(location_name: str) -> List[Dict]:
        """Get all samples for a location"""
        db = MongoDB.get_db()
        cursor = db.raw_samples.find({"location_name": location_name})
        return await cursor.to_list(length=None)
    
    @staticmethod
    async def get_processed_results_by_location(location_name: str) -> List[Dict]:
        """Get processed results for a location"""
        db = MongoDB.get_db()
        cursor = db.processed_results.find({"location_name": location_name})
        return await cursor.to_list(length=None)
    
    @staticmethod
    async def get_all_locations() -> List[Dict]:
        """Get all unique locations"""
        db = MongoDB.get_db()
        cursor = db.locations.find({})
        return await cursor.to_list(length=None)
    
    @staticmethod
    async def update_location_stats(location_name: str, stats: Dict):
        """Update location statistics"""
        db = MongoDB.get_db()
        await db.locations.update_one(
            {"location_name": location_name},
            {"$set": {**stats, "last_updated": datetime.utcnow()}},
            upsert=True
        )
    
    @staticmethod
    async def get_dashboard_stats() -> Dict:
        """Get overall dashboard statistics"""
        db = MongoDB.get_db()
        
        total_samples = await db.raw_samples.count_documents({})
        total_locations = await db.locations.count_documents({})
        
        # Get classification distribution
        pipeline = [
            {
                "$group": {
                    "_id": "$hmpi.classification",
                    "count": {"$sum": 1}
                }
            }
        ]
        classification_dist = await db.processed_results.aggregate(pipeline).to_list(None)
        
        # Get average HMPI
        avg_pipeline = [
            {
                "$group": {
                    "_id": None,
                    "avg_hmpi": {"$avg": "$hmpi.value"}
                }
            }
        ]
        avg_result = await db.processed_results.aggregate(avg_pipeline).to_list(None)
        avg_hmpi = avg_result[0]["avg_hmpi"] if avg_result else 0
        
        return {
            "total_samples": total_samples,
            "total_locations": total_locations,
            "average_hmpi": round(avg_hmpi, 2),
            "classification_distribution": {
                item["_id"]: item["count"] for item in classification_dist
            }
        }
    
    @staticmethod
    async def save_chat_message(session_id: str, role: str, content: str, metadata: Dict = None):
        """Save chat message"""
        db = MongoDB.get_db()
        
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow(),
            "metadata": metadata or {}
        }
        
        await db.chat_history.update_one(
            {"session_id": session_id},
            {
                "$push": {"messages": message},
                "$set": {"updated_at": datetime.utcnow()},
                "$setOnInsert": {"created_at": datetime.utcnow()}
            },
            upsert=True
        )
    
    @staticmethod
    async def get_chat_history(session_id: str, limit: int = 50) -> List[Dict]:
        """Get chat history for a session"""
        db = MongoDB.get_db()
        
        result = await db.chat_history.find_one({"session_id": session_id})
        if result and "messages" in result:
            return result["messages"][-limit:]
        return []
    
    @staticmethod
    async def get_map_data() -> List[Dict]:
        """Get data for map visualization"""
        db = MongoDB.get_db()
        
        pipeline = [
            {
                "$lookup": {
                    "from": "processed_results",
                    "localField": "sample_id",
                    "foreignField": "sample_id",
                    "as": "result"
                }
            },
            {
                "$unwind": "$result"
            },
            {
                "$project": {
                    "location_name": 1,
                    "latitude": 1,
                    "longitude": 1,
                    "sample_date": 1,
                    "hmpi_value": "$result.hmpi.value",
                    "classification": "$result.hmpi.classification",
                    "risk_level": "$result.risk_level"
                }
            }
        ]
        
        cursor = db.raw_samples.aggregate(pipeline)
        return await cursor.to_list(length=None)

# Initialize database connection
mongodb = MongoDB()
db_ops = DatabaseOperations()
