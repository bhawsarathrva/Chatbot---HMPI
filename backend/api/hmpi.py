from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel, Field
from typing import Dict, Optional, List
from core.hmpi_calculator import hmpi_calculator
from database import db_ops
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

# Request/Response models
class MetalConcentrations(BaseModel):
    """Metal concentrations model"""
    concentrations: Dict[str, float] = Field(..., description="Metal concentrations in µg/L")
    weights: Optional[Dict[str, float]] = Field(None, description="Optional weights for HMPI calculation")

class HMPIResult(BaseModel):
    """HMPI calculation result"""
    hmpi: Dict
    hei: Dict
    cd: Dict
    risk_assessment: Dict
    recommendations: List[str]

@router.post("/calculate", response_model=HMPIResult)
async def calculate_hmpi(data: MetalConcentrations):
    """
    Calculate HMPI, HEI, and CD for given metal concentrations
    
    - **concentrations**: Dictionary of metal names and concentrations (µg/L)
    - **weights**: Optional weights for HMPI calculation (default: equal weights)
    
    Example:
    ```json
    {
        "concentrations": {
            "arsenic": 15.5,
            "cadmium": 2.3,
            "lead": 12.0,
            "chromium": 45.0
        }
    }
    ```
    """
    try:
        # Calculate all indices
        result = hmpi_calculator.calculate_all_indices(
            metal_concentrations=data.concentrations,
            weights=data.weights
        )
        
        # Get recommendations
        recommendations = hmpi_calculator.get_recommendations(result)
        
        return HMPIResult(
            **result,
            recommendations=recommendations
        )
        
    except Exception as e:
        logger.error(f"Error calculating HMPI: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/standards")
async def get_standards():
    """
    Get WHO/BIS standards for all heavy metals
    
    Returns standard limits in µg/L for each metal
    """
    from config import settings
    
    return {
        "standards": settings.METAL_STANDARDS,
        "unit": "µg/L",
        "source": "WHO/BIS Guidelines"
    }

@router.get("/standards/{metal}")
async def get_metal_standard(metal: str):
    """
    Get WHO/BIS standard for a specific metal
    
    - **metal**: Metal name (e.g., arsenic, lead, cadmium)
    """
    from config import settings
    
    metal_lower = metal.lower()
    
    if metal_lower not in settings.METAL_STANDARDS:
        raise HTTPException(
            status_code=404,
            detail=f"Standard not found for metal: {metal}"
        )
    
    # Health information
    health_info = {
        "arsenic": {
            "health_effects": "Long-term exposure causes skin lesions, cancer, cardiovascular disease, and neurotoxicity.",
            "acute_effects": "Acute poisoning can be fatal.",
            "vulnerable_groups": "All populations, especially children"
        },
        "cadmium": {
            "health_effects": "Accumulates in kidneys causing renal dysfunction. Affects bone metabolism.",
            "acute_effects": "Gastrointestinal distress, respiratory issues.",
            "vulnerable_groups": "Pregnant women, children"
        },
        "lead": {
            "health_effects": "Affects neurological development in children, causes hypertension and kidney damage in adults.",
            "acute_effects": "Abdominal pain, anemia, neurological symptoms.",
            "vulnerable_groups": "Children under 6, pregnant women"
        },
        "chromium": {
            "health_effects": "Hexavalent chromium is carcinogenic. Causes skin and respiratory problems.",
            "acute_effects": "Skin irritation, respiratory distress.",
            "vulnerable_groups": "Industrial workers, general population"
        },
        "mercury": {
            "health_effects": "Affects nervous system, kidneys, and developing fetus. Causes tremors and memory problems.",
            "acute_effects": "Neurological symptoms, kidney damage.",
            "vulnerable_groups": "Pregnant women, children, fish consumers"
        }
    }
    
    return {
        "metal": metal,
        "standard": settings.METAL_STANDARDS[metal_lower],
        "unit": "µg/L",
        "source": "WHO/BIS",
        "health_information": health_info.get(metal_lower, {
            "health_effects": "Health information not available",
            "acute_effects": "Consult health professional",
            "vulnerable_groups": "General population"
        })
    }

@router.get("/thresholds")
async def get_thresholds():
    """
    Get HMPI classification thresholds
    
    Returns thresholds for Safe, Moderate, Unsafe, and Critical classifications
    """
    from config import settings
    
    return {
        "thresholds": settings.HMPI_THRESHOLDS,
        "classifications": {
            "Safe": f"< {settings.HMPI_THRESHOLDS['safe']}",
            "Moderate": f"{settings.HMPI_THRESHOLDS['safe']} - {settings.HMPI_THRESHOLDS['moderate']}",
            "Unsafe": f"{settings.HMPI_THRESHOLDS['moderate']} - {settings.HMPI_THRESHOLDS['unsafe']}",
            "Critical": f"> {settings.HMPI_THRESHOLDS['unsafe']}"
        }
    }

@router.post("/batch-calculate")
async def batch_calculate(samples: List[MetalConcentrations]):
    """
    Calculate HMPI for multiple samples in batch
    
    - **samples**: List of metal concentration dictionaries
    """
    try:
        results = []
        
        for i, sample in enumerate(samples):
            result = hmpi_calculator.calculate_all_indices(
                metal_concentrations=sample.concentrations,
                weights=sample.weights
            )
            
            results.append({
                "sample_index": i,
                "hmpi_value": result["hmpi"]["hmpi_value"],
                "classification": result["hmpi"]["classification"],
                "risk_level": result["risk_assessment"]["risk_level"]
            })
        
        return {
            "total_samples": len(samples),
            "results": results
        }
        
    except Exception as e:
        logger.error(f"Error in batch calculation: {e}")
        raise HTTPException(status_code=500, detail=str(e))
