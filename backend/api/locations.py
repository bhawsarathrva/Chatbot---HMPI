from fastapi import APIRouter, HTTPException
from database import db_ops
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/")
async def get_all_locations():
    """Get all available locations"""
    try:
        locations = await db_ops.get_all_locations()
        
        return {
            "success": True,
            "total_locations": len(locations),
            "locations": locations
        }
        
    except Exception as e:
        logger.error(f"Error getting locations: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{location_name}/details")
async def get_location_details(location_name: str):
    """Get detailed information for a specific location"""
    try:
        # Get processed results
        results = await db_ops.get_processed_results_by_location(location_name)
        
        if not results:
            raise HTTPException(
                status_code=404,
                detail=f"No data found for location: {location_name}"
            )
        
        # Get raw samples
        samples = await db_ops.get_samples_by_location(location_name)
        
        return {
            "success": True,
            "location_name": location_name,
            "total_samples": len(samples),
            "latest_result": results[0] if results else None,
            "all_results": results
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting location details: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{location_name}/history")
async def get_location_history(location_name: str, limit: int = 50):
    """Get historical HMPI data for a location"""
    try:
        results = await db_ops.get_processed_results_by_location(location_name)
        
        if not results:
            raise HTTPException(
                status_code=404,
                detail=f"No data found for location: {location_name}"
            )
        
        # Extract historical data
        history = [
            {
                "date": result.get("calculated_date"),
                "hmpi": result["hmpi"]["value"],
                "classification": result["hmpi"]["classification"],
                "risk_level": result["risk_level"]
            }
            for result in results[:limit]
        ]
        
        return {
            "success": True,
            "location_name": location_name,
            "history": history
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting location history: {e}")
        raise HTTPException(status_code=500, detail=str(e))
