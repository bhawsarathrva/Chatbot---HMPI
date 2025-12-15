from langchain.tools import Tool
from langchain.pydantic_v1 import BaseModel, Field
from database import db_ops
from core.hmpi_calculator import hmpi_calculator
from typing import Dict, List, Optional
import json
import logging

logger = logging.getLogger(__name__)

# Pydantic models for tool inputs
class LocationInput(BaseModel):
    """Input for location-based queries"""
    location_name: str = Field(description="Name of the location/city to query")

class HMPICalculationInput(BaseModel):
    """Input for HMPI calculation"""
    metal_concentrations: Dict[str, float] = Field(
        description="Dictionary of metal names and their concentrations in µg/L"
    )

class MetalInfoInput(BaseModel):
    """Input for metal information queries"""
    metal_name: str = Field(description="Name of the heavy metal (e.g., arsenic, lead, cadmium)")

# Tool functions
async def get_location_data_tool(location_name: str) -> str:
    """Get heavy metal data for a specific location"""
    try:
        results = await db_ops.get_processed_results_by_location(location_name)
        
        if not results:
            return f"No data found for location: {location_name}"
        
        # Get latest result
        latest = results[0]
        
        response = f"""Location: {location_name}
        
Latest HMPI Analysis:
- HMPI Value: {latest['hmpi']['value']}
- Classification: {latest['hmpi']['classification']}
- Risk Level: {latest['risk_level']}
- Sample Date: {latest.get('calculated_date', 'N/A')}

Metals Exceeding Standards:
"""
        if latest['risk_assessment']['metals_of_concern']:
            for metal in latest['risk_assessment']['metals_of_concern']:
                response += f"- {metal['metal']}: {metal['concentration']} µg/L ({metal['ratio']}x standard)\n"
        else:
            response += "None\n"
        
        response += f"\nTotal Samples Available: {len(results)}"
        
        return response
        
    except Exception as e:
        logger.error(f"Error in get_location_data_tool: {e}")
        return f"Error retrieving data: {str(e)}"

async def calculate_hmpi_tool(metal_concentrations: Dict[str, float]) -> str:
    """Calculate HMPI for given metal concentrations"""
    try:
        # Parse if string
        if isinstance(metal_concentrations, str):
            metal_concentrations = json.loads(metal_concentrations)
        
        result = hmpi_calculator.calculate_all_indices(metal_concentrations)
        
        response = f"""HMPI Calculation Results:

HMPI: {result['hmpi']['hmpi_value']} - {result['hmpi']['classification']}
HEI: {result['hei']['value']} - {result['hei']['classification']}
CD: {result['cd']['value']} - {result['cd']['classification']}
Risk Level: {result['risk_assessment']['risk_level']}
Treatment Required: {'Yes' if result['risk_assessment']['treatment_required'] else 'No'}

Individual Metal Indices:
"""
        for metal, index in result['hmpi']['individual_indices'].items():
            response += f"- {metal}: {index}\n"
        
        if result['risk_assessment']['metals_of_concern']:
            response += "\nMetals of Concern:\n"
            for metal in result['risk_assessment']['metals_of_concern']:
                response += f"- {metal['metal']}: {metal['ratio']}x standard\n"
        
        return response
        
    except Exception as e:
        logger.error(f"Error in calculate_hmpi_tool: {e}")
        return f"Error calculating HMPI: {str(e)}"

async def get_metal_standard_tool(metal_name: str) -> str:
    """Get WHO/BIS standard for a specific metal"""
    try:
        from config import settings
        
        metal_lower = metal_name.lower()
        standards = settings.METAL_STANDARDS
        
        if metal_lower not in standards:
            return f"Standard not found for metal: {metal_name}"
        
        standard = standards[metal_lower]
        
        # Metal-specific health information
        health_info = {
            "arsenic": "Long-term exposure causes skin lesions, cancer, cardiovascular disease, and neurotoxicity.",
            "cadmium": "Accumulates in kidneys causing renal dysfunction. Affects bone metabolism leading to osteoporosis.",
            "lead": "Affects children's neurological development, causes reduced IQ and behavioral problems. In adults causes hypertension and kidney damage.",
            "chromium": "Hexavalent chromium (Cr-VI) is highly toxic and carcinogenic. Causes skin irritation and respiratory problems.",
            "mercury": "Affects nervous system, kidneys, and developing fetus. Causes tremors and memory problems.",
            "copper": "Essential in small amounts but toxic in excess. Causes gastrointestinal distress and liver damage.",
            "nickel": "Can cause allergic reactions and respiratory issues. Carcinogenic in high concentrations.",
            "zinc": "Essential nutrient but toxic in excess. Causes nausea, vomiting, and immune system problems.",
            "iron": "Essential nutrient. Excess causes gastrointestinal issues and organ damage.",
            "manganese": "Essential nutrient. Excess causes neurological problems similar to Parkinson's disease."
        }
        
        response = f"""Metal: {metal_name.capitalize()}
WHO/BIS Standard: {standard} µg/L

Health Effects:
{health_info.get(metal_lower, 'Health information not available.')}

Recommended Treatment:
"""
        if metal_lower in ["arsenic", "lead", "cadmium"]:
            response += "- Reverse Osmosis (RO) filtration\n- Ion exchange\n- Activated alumina"
        elif metal_lower in ["chromium", "mercury"]:
            response += "- Chemical reduction\n- Activated carbon\n- Reverse Osmosis"
        else:
            response += "- Standard water filtration\n- Reverse Osmosis\n- Activated carbon"
        
        return response
        
    except Exception as e:
        logger.error(f"Error in get_metal_standard_tool: {e}")
        return f"Error retrieving standard: {str(e)}"

async def get_all_locations_tool() -> str:
    """Get list of all available locations"""
    try:
        locations = await db_ops.get_all_locations()
        
        if not locations:
            return "No locations found in database."
        
        response = "Available Locations:\n\n"
        for loc in locations:
            response += f"- {loc['location_name']}: "
            response += f"Avg HMPI: {loc.get('average_hmpi', 'N/A')}, "
            response += f"Samples: {loc.get('total_samples', 0)}, "
            response += f"Trend: {loc.get('trend', 'Unknown')}\n"
        
        return response
        
    except Exception as e:
        logger.error(f"Error in get_all_locations_tool: {e}")
        return f"Error retrieving locations: {str(e)}"

async def get_dashboard_stats_tool() -> str:
    """Get overall dashboard statistics"""
    try:
        stats = await db_ops.get_dashboard_stats()
        
        response = f"""Overall Statistics:

Total Samples: {stats['total_samples']}
Total Locations: {stats['total_locations']}
Average HMPI: {stats['average_hmpi']}

Classification Distribution:
"""
        for classification, count in stats['classification_distribution'].items():
            response += f"- {classification}: {count} samples\n"
        
        return response
        
    except Exception as e:
        logger.error(f"Error in get_dashboard_stats_tool: {e}")
        return f"Error retrieving statistics: {str(e)}"

# Create tools
def get_hmpi_tools() -> List[Tool]:
    """Get list of tools for the LangChain agent"""
    
    tools = [
        Tool(
            name="get_location_data",
            func=lambda x: get_location_data_tool(x),
            description="""Useful for getting heavy metal pollution data for a specific location or city.
            Input should be the location name as a string.
            Returns HMPI value, classification, risk level, and metals exceeding standards."""
        ),
        Tool(
            name="calculate_hmpi",
            func=lambda x: calculate_hmpi_tool(x),
            description="""Useful for calculating HMPI, HEI, and CD for given metal concentrations.
            Input should be a JSON string with metal names as keys and concentrations (µg/L) as values.
            Example: '{"arsenic": 15.5, "lead": 12.0, "cadmium": 2.3}'
            Returns calculated indices and classification."""
        ),
        Tool(
            name="get_metal_standard",
            func=lambda x: get_metal_standard_tool(x),
            description="""Useful for getting WHO/BIS standard limits and health information for a specific heavy metal.
            Input should be the metal name as a string (e.g., 'arsenic', 'lead', 'cadmium').
            Returns standard limit, health effects, and treatment recommendations."""
        ),
        Tool(
            name="get_all_locations",
            func=lambda: get_all_locations_tool(),
            description="""Useful for getting a list of all available locations in the database.
            No input required.
            Returns list of locations with their average HMPI, sample count, and trend."""
        ),
        Tool(
            name="get_dashboard_statistics",
            func=lambda: get_dashboard_stats_tool(),
            description="""Useful for getting overall system statistics and summary.
            No input required.
            Returns total samples, locations, average HMPI, and classification distribution."""
        )
    ]
    
    return tools
