"""
🚀 Automated Data Pipeline for HMPI Chatbot
===========================================

This is the main orchestration module that coordinates all data pipeline operations.

Architecture Tier: 2 (Intermediate - Recommended)
Tech Stack: Prefect + MongoDB + ChromaDB + Pinecone + MLflow
"""

import os
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging
from dataclasses import dataclass

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/data_pipeline.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


@dataclass
class PipelineConfig:
    """Configuration for the data pipeline"""
    
    # Directories
    RAW_DATA_DIR: Path = Path("data/raw")
    PROCESSED_DATA_DIR: Path = Path("data/processed")
    EMBEDDINGS_DIR: Path = Path("data/embeddings")
    MODELS_DIR: Path = Path("models")
    LOGS_DIR: Path = Path("logs")
    
    # MongoDB
    MONGODB_URI: str = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
    MONGODB_DB_NAME: str = os.getenv("MONGODB_DB_NAME", "hmpi_platform")
    
    # PostgreSQL (for metadata and pipeline tracking)
    POSTGRES_URI: str = os.getenv("POSTGRES_URI", "postgresql://localhost/hmpi_pipeline")
    
    # Vector Databases
    CHROMADB_PATH: Path = Path("backend/database/chroma_db")
    PINECONE_API_KEY: str = os.getenv("PINECONE_API_KEY", "")
    PINECONE_INDEX_NAME: str = os.getenv("PINECONE_INDEX_NAME", "hmpi-knowledge")
    
    # OpenAI
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_EMBEDDING_MODEL: str = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-ada-002")
    
    # MinIO / S3 (Optional - for object storage)
    MINIO_ENDPOINT: str = os.getenv("MINIO_ENDPOINT", "localhost:9000")
    MINIO_ACCESS_KEY: str = os.getenv("MINIO_ACCESS_KEY", "")
    MINIO_SECRET_KEY: str = os.getenv("MINIO_SECRET_KEY", "")
    MINIO_BUCKET: str = os.getenv("MINIO_BUCKET", "hmpi-data")
    
    # MLflow
    MLFLOW_TRACKING_URI: str = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
    
    # Pipeline Settings
    BATCH_SIZE: int = 50  # Documents to process in one batch
    TRAINING_THRESHOLD: int = 100  # Trigger training after N new documents
    EMBEDDING_CHUNK_SIZE: int = 1000  # Characters per chunk
    EMBEDDING_CHUNK_OVERLAP: int = 200  # Overlap between chunks
    
    # Scheduling
    INGESTION_SCHEDULE: str = "0 2 * * *"  # Daily at 2 AM
    TRAINING_SCHEDULE: str = "0 4 * * 0"  # Weekly on Sunday at 4 AM
    
    def __post_init__(self):
        """Create necessary directories"""
        for dir_path in [
            self.RAW_DATA_DIR,
            self.PROCESSED_DATA_DIR,
            self.EMBEDDINGS_DIR,
            self.MODELS_DIR,
            self.LOGS_DIR,
            self.CHROMADB_PATH
        ]:
            dir_path.mkdir(parents=True, exist_ok=True)


class DataPipelineOrchestrator:
    """
    Main orchestrator for the automated data pipeline.
    
    Responsibilities:
    1. Monitor data sources
    2. Trigger ingestion workflows
    3. Coordinate processing stages
    4. Manage storage operations
    5. Trigger training when thresholds are met
    """
    
    def __init__(self, config: Optional[PipelineConfig] = None):
        self.config = config or PipelineConfig()
        logger.info("🚀 Data Pipeline Orchestrator initialized")
        
    def run_full_pipeline(self, source: str = "all") -> Dict:
        """
        Run the complete data pipeline
        
        Args:
            source: Which data source to process ('pdf', 'api', 'web', 'all')
            
        Returns:
            Dict with pipeline execution results
        """
        logger.info(f"Starting full pipeline for source: {source}")
        
        results = {
            "start_time": datetime.now().isoformat(),
            "source": source,
            "stages": {}
        }
        
        try:
            # Stage 1: Data Collection
            logger.info("📥 Stage 1: Data Collection")
            collection_result = self.collect_data(source)
            results["stages"]["collection"] = collection_result
            
            # Stage 2: Data Validation
            logger.info("✅ Stage 2: Data Validation")
            validation_result = self.validate_data(collection_result)
            results["stages"]["validation"] = validation_result
            
            # Stage 3: Data Processing
            logger.info("⚙️ Stage 3: Data Processing")
            processing_result = self.process_data(validation_result)
            results["stages"]["processing"] = processing_result
            
            # Stage 4: Data Storage
            logger.info("💾 Stage 4: Data Storage")
            storage_result = self.store_data(processing_result)
            results["stages"]["storage"] = storage_result
            
            # Stage 5: Vectorization
            logger.info("🔢 Stage 5: Vectorization")
            vectorization_result = self.vectorize_data(storage_result)
            results["stages"]["vectorization"] = vectorization_result
            
            # Stage 6: Check Training Trigger
            logger.info("🎯 Stage 6: Training Check")
            training_result = self.check_training_trigger()
            results["stages"]["training_check"] = training_result
            
            results["status"] = "success"
            results["end_time"] = datetime.now().isoformat()
            
            logger.info(f"✅ Pipeline completed successfully")
            
        except Exception as e:
            logger.error(f"❌ Pipeline failed: {str(e)}", exc_info=True)
            results["status"] = "failed"
            results["error"] = str(e)
            results["end_time"] = datetime.now().isoformat()
            
        return results
    
    def collect_data(self, source: str) -> Dict:
        """Stage 1: Collect data from various sources"""
        from pipeline.collectors import (
            PDFCollector,
            APICollector,
            WebScraperCollector,
            FileMonitorCollector
        )
        
        collected_data = {
            "pdf_files": [],
            "api_data": [],
            "web_data": [],
            "monitored_files": []
        }
        
        if source in ["pdf", "all"]:
            pdf_collector = PDFCollector(self.config)
            collected_data["pdf_files"] = pdf_collector.collect()
            
        if source in ["api", "all"]:
            api_collector = APICollector(self.config)
            collected_data["api_data"] = api_collector.collect()
            
        if source in ["web", "all"]:
            web_collector = WebScraperCollector(self.config)
            collected_data["web_data"] = web_collector.collect()
            
        # Always monitor for new files
        file_monitor = FileMonitorCollector(self.config)
        collected_data["monitored_files"] = file_monitor.collect()
        
        total_items = sum(len(v) if isinstance(v, list) else 0 
                         for v in collected_data.values())
        
        logger.info(f"📦 Collected {total_items} items from {source}")
        
        return {
            "total_items": total_items,
            "data": collected_data,
            "timestamp": datetime.now().isoformat()
        }
    
    def validate_data(self, collection_result: Dict) -> Dict:
        """Stage 2: Validate collected data"""
        from pipeline.validators import DataValidator
        
        validator = DataValidator(self.config)
        validation_results = validator.validate_all(collection_result["data"])
        
        logger.info(f"✅ Validated {validation_results['total_validated']} items, "
                   f"{validation_results['passed']} passed, "
                   f"{validation_results['failed']} failed")
        
        return validation_results
    
    def process_data(self, validation_result: Dict) -> Dict:
        """Stage 3: Process and transform data"""
        from pipeline.processors import DataProcessor
        
        processor = DataProcessor(self.config)
        processing_results = processor.process_all(validation_result["valid_data"])
        
        logger.info(f"⚙️ Processed {processing_results['total_processed']} items")
        
        return processing_results
    
    def store_data(self, processing_result: Dict) -> Dict:
        """Stage 4: Store data in databases"""
        from pipeline.storage import StorageManager
        
        storage_manager = StorageManager(self.config)
        storage_results = storage_manager.store_all(processing_result["processed_data"])
        
        logger.info(f"💾 Stored {storage_results['total_stored']} items")
        
        return storage_results
    
    def vectorize_data(self, storage_result: Dict) -> Dict:
        """Stage 5: Generate embeddings and store in vector DBs"""
        from pipeline.vectorizers import VectorizationManager
        
        vectorizer = VectorizationManager(self.config)
        vectorization_results = vectorizer.vectorize_all(storage_result["stored_data"])
        
        logger.info(f"🔢 Vectorized {vectorization_results['total_vectorized']} items")
        
        return vectorization_results
    
    def check_training_trigger(self) -> Dict:
        """Stage 6: Check if training should be triggered"""
        from pipeline.training import TrainingManager
        
        training_manager = TrainingManager(self.config)
        
        # Check if we have enough new data to trigger training
        new_data_count = training_manager.get_new_data_count()
        
        if new_data_count >= self.config.TRAINING_THRESHOLD:
            logger.info(f"🎯 Training threshold reached: {new_data_count} >= {self.config.TRAINING_THRESHOLD}")
            logger.info("🚀 Triggering training pipeline...")
            
            training_result = training_manager.trigger_training()
            return {
                "triggered": True,
                "new_data_count": new_data_count,
                "training_result": training_result
            }
        else:
            logger.info(f"📊 New data count: {new_data_count}/{self.config.TRAINING_THRESHOLD} (threshold not reached)")
            return {
                "triggered": False,
                "new_data_count": new_data_count,
                "threshold": self.config.TRAINING_THRESHOLD
            }
    
    def run_monitoring(self) -> Dict:
        """Run pipeline monitoring and health checks"""
        from pipeline.monitoring import PipelineMonitor
        
        monitor = PipelineMonitor(self.config)
        health_status = monitor.check_health()
        
        logger.info(f"🏥 Pipeline Health: {health_status['status']}")
        
        return health_status


def main():
    """Main entry point for the data pipeline"""
    import argparse
    
    parser = argparse.ArgumentParser(description="HMPI Data Pipeline")
    parser.add_argument(
        "--source",
        type=str,
        default="all",
        choices=["pdf", "api", "web", "all"],
        help="Data source to process"
    )
    parser.add_argument(
        "--mode",
        type=str,
        default="full",
        choices=["full", "monitor", "health"],
        help="Pipeline mode"
    )
    
    args = parser.parse_args()
    
    # Initialize pipeline
    config = PipelineConfig()
    orchestrator = DataPipelineOrchestrator(config)
    
    if args.mode == "full":
        # Run full pipeline
        result = orchestrator.run_full_pipeline(source=args.source)
        print(f"\n{'='*60}")
        print(f"Pipeline Result: {result['status'].upper()}")
        print(f"{'='*60}")
        
        for stage, stage_result in result.get("stages", {}).items():
            print(f"\n{stage.upper()}:")
            print(f"  {stage_result}")
            
    elif args.mode == "monitor":
        # Run monitoring
        health = orchestrator.run_monitoring()
        print(f"\nPipeline Health: {health}")
        
    elif args.mode == "health":
        # Quick health check
        health = orchestrator.run_monitoring()
        print(f"Status: {health['status']}")


if __name__ == "__main__":
    main()
