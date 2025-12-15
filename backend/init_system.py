"""
HMPI Platform - Quick Start Script

This script initializes the knowledge base with essential HMPI information.
Run this after setting up your environment variables.
"""

import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import mongodb, pinecone_db, pinecone_ops
from ai.langchain_agent import chatbot
from config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Knowledge base documents
KNOWLEDGE_DOCUMENTS = [
    {
        "text": """Heavy Metal Pollution Index (HMPI) is a comprehensive method for assessing groundwater quality with respect to heavy metal contamination. HMPI is calculated using the formula: HMPI = Σ(Wi × Qi) / ΣWi, where Wi is the weight of the ith parameter and Qi is the sub-index calculated as Qi = (Ci/Si) × 100, where Ci is the concentration and Si is the standard limit.""",
        "category": "HMPI",
        "source": "methodology"
    },
    {
        "text": """HMPI Classification: Values less than 100 indicate low pollution (safe for drinking). Values between 100-200 indicate medium pollution (treatment required). Values between 200-300 indicate high pollution (unsuitable for drinking). Values above 300 indicate very high pollution (comprehensive treatment needed).""",
        "category": "HMPI",
        "source": "classification"
    },
    {
        "text": """Arsenic (As): WHO guideline value is 10 µg/L. Long-term exposure causes skin lesions, cancer, cardiovascular disease, and neurotoxicity. Arsenic contamination in groundwater is primarily from natural sources like rock weathering and industrial discharge.""",
        "category": "Health",
        "source": "WHO"
    },
    {
        "text": """Cadmium (Cd): WHO guideline value is 3 µg/L. Cadmium accumulates in kidneys causing renal dysfunction. It also affects bone metabolism leading to osteoporosis. Sources include industrial effluents, battery manufacturing, and mining activities.""",
        "category": "Health",
        "source": "WHO"
    },
    {
        "text": """Lead (Pb): WHO guideline value is 10 µg/L. Lead exposure affects children's neurological development, causing reduced IQ and behavioral problems. In adults, it causes hypertension, kidney damage, and reproductive issues.""",
        "category": "Health",
        "source": "WHO"
    },
    {
        "text": """Treatment methods for heavy metal contaminated water include reverse osmosis (95-99% removal), ion exchange (specific for certain metals), activated carbon adsorption (for organic-bound metals), and membrane filtration. Selection depends on water quality, metal types, and economic considerations.""",
        "category": "Treatment",
        "source": "remediation"
    },
    {
        "text": """In India, groundwater contamination by heavy metals affects millions. Arsenic contamination is severe in West Bengal, Bihar, and Uttar Pradesh. The Bureau of Indian Standards (BIS) and Central Pollution Control Board (CPCB) provide guidelines for water quality monitoring.""",
        "category": "Indian_Context",
        "source": "BIS_CPCB"
    },
    {
        "text": """Heavy Metal Evaluation Index (HEI) is calculated as: HEI = Σ(Ci/Si). HEI values less than 10 indicate low pollution, 10-20 indicate medium pollution, and greater than 20 indicate high pollution requiring immediate attention.""",
        "category": "HMPI",
        "source": "methodology"
    },
    {
        "text": """Contamination Degree (CD) is calculated as: CD = Σ(Ci/Si - 1). CD values less than 1 indicate low contamination, 1-3 indicate moderate contamination, and greater than 3 indicate high contamination.""",
        "category": "HMPI",
        "source": "methodology"
    },
    {
        "text": """Chromium (Cr): WHO guideline value is 50 µg/L for total chromium. Hexavalent chromium (Cr-VI) is highly toxic and carcinogenic. It causes skin irritation, respiratory problems, and kidney damage. Sources include tanning industries, electroplating, and textile manufacturing.""",
        "category": "Health",
        "source": "WHO"
    }
]

async def initialize_system():
    """Initialize the HMPI platform"""
    try:
        logger.info("🚀 Starting HMPI Platform Initialization...")
        
        # Step 1: Connect to MongoDB
        logger.info("📊 Connecting to MongoDB...")
        await mongodb.connect_db()
        logger.info("✅ MongoDB connected")
        
        # Step 2: Connect to Pinecone
        logger.info("🔍 Connecting to Pinecone...")
        await pinecone_db.connect_pinecone()
        logger.info("✅ Pinecone connected")
        
        # Step 3: Initialize chatbot
        logger.info("🤖 Initializing chatbot...")
        await chatbot.initialize_vector_store()
        await chatbot.initialize_agent()
        logger.info("✅ Chatbot initialized")
        
        # Step 4: Populate knowledge base
        logger.info("📚 Populating knowledge base...")
        
        for i, doc in enumerate(KNOWLEDGE_DOCUMENTS):
            try:
                # Generate embedding
                embedding = await chatbot.embeddings.aembed_query(doc["text"])
                
                # Add to Pinecone
                await pinecone_ops.add_knowledge_document(
                    doc_id=f"init_doc_{i}",
                    embedding=embedding,
                    text=doc["text"],
                    category=doc["category"],
                    source=doc["source"]
                )
                
                logger.info(f"  ✓ Added document {i+1}/{len(KNOWLEDGE_DOCUMENTS)}")
                
            except Exception as e:
                logger.error(f"  ✗ Error adding document {i}: {e}")
        
        logger.info("✅ Knowledge base populated")
        
        # Step 5: Test the system
        logger.info("🧪 Testing system...")
        
        test_response = await chatbot.chat(
            message="What is HMPI?",
            session_id="test_session"
        )
        
        logger.info(f"✅ Test successful! Response: {test_response['response'][:100]}...")
        
        logger.info("\n" + "="*60)
        logger.info("🎉 HMPI Platform Initialized Successfully!")
        logger.info("="*60)
        logger.info(f"\n📍 API URL: http://{settings.HOST}:{settings.PORT}")
        logger.info(f"📚 API Docs: http://{settings.HOST}:{settings.PORT}/docs")
        logger.info(f"🏥 Health Check: http://{settings.HOST}:{settings.PORT}/health")
        logger.info("\n" + "="*60)
        
    except Exception as e:
        logger.error(f"❌ Initialization failed: {e}")
        raise
    finally:
        # Cleanup
        await mongodb.close_db()

if __name__ == "__main__":
    asyncio.run(initialize_system())
