from fastapi import APIRouter, HTTPException
from database import db_ops
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/stats")
async def get_dashboard_stats():
    """
    Get overall dashboard statistics
    
    Returns:
    - Total samples
    - Total locations
    - Average HMPI
    - Classification distribution
    """
    try:
        stats = await db_ops.get_dashboard_stats()
        return {"success": True, **stats}
        
    except Exception as e:
        logger.error(f"Error getting dashboard stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/map-data")
async def get_map_data():
    """
    Get data for map visualization
    
    Returns location coordinates with HMPI values and classifications
    """
    try:
        map_data = await db_ops.get_map_data()
        
        return {
            "success": True,
            "total_points": len(map_data),
            "data": map_data
        }
        
    except Exception as e:
        logger.error(f"Error getting map data: {e}")
        raise HTTPException(status_code=500, detail=str(e))
