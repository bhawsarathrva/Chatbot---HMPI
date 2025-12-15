from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from config import settings
from database import mongodb, pinecone_db
from ai.langchain_agent import chatbot
import logging
from loguru import logger
import sys

# Configure logging
logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    level=settings.LOG_LEVEL
)
logger.add(
    settings.LOG_FILE,
    rotation="500 MB",
    retention="10 days",
    level=settings.LOG_LEVEL
)

# Lifespan context manager for startup/shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("🚀 Starting HMPI Analysis Platform...")
    
    try:
        # Connect to MongoDB
        await mongodb.connect_db()
        
        # Connect to Pinecone
        await pinecone_db.connect_pinecone()
        
        # Initialize chatbot
        await chatbot.initialize_vector_store()
        await chatbot.initialize_agent()
        
        logger.info("✅ All services initialized successfully")
        
    except Exception as e:
        logger.error(f"❌ Startup error: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down...")
    await mongodb.close_db()

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-powered Heavy Metal Pollution Index Analysis Platform",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import routers
from api import upload, hmpi, chatbot_api, locations, dashboard

# Include routers
app.include_router(upload.router, prefix=f"{settings.API_V1_PREFIX}/upload", tags=["Upload"])
app.include_router(hmpi.router, prefix=f"{settings.API_V1_PREFIX}/hmpi", tags=["HMPI"])
app.include_router(chatbot_api.router, prefix=f"{settings.API_V1_PREFIX}/chat", tags=["Chatbot"])
app.include_router(locations.router, prefix=f"{settings.API_V1_PREFIX}/locations", tags=["Locations"])
app.include_router(dashboard.router, prefix=f"{settings.API_V1_PREFIX}/dashboard", tags=["Dashboard"])

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Welcome to HMPI Analysis Platform API",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/health"
    }

# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Check MongoDB
        db = mongodb.get_db()
        await db.command("ping")
        mongo_status = "healthy"
    except:
        mongo_status = "unhealthy"
    
    try:
        # Check Pinecone
        stats = await pinecone_db.get_index_stats()
        pinecone_status = "healthy"
    except:
        pinecone_status = "unhealthy"
    
    return {
        "status": "healthy" if mongo_status == "healthy" and pinecone_status == "healthy" else "degraded",
        "services": {
            "mongodb": mongo_status,
            "pinecone": pinecone_status,
            "chatbot": "healthy" if chatbot.agent else "not_initialized"
        }
    }

# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error"}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
