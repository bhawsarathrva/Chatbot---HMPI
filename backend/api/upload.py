from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import List
import pandas as pd
import io
from datetime import datetime
from core.hmpi_calculator import hmpi_calculator
from database import db_ops
import logging
import uuid

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/dataset")
async def upload_dataset(file: UploadFile = File(...)):
    """
    Upload CSV/Excel dataset with heavy metal concentrations
    
    Expected columns:
    - location_name, latitude, longitude
    - arsenic, cadmium, chromium, copper, lead, mercury, nickel, zinc, iron, manganese
    - Optional: sample_date, depth_meters, water_source, ph, tds, temperature
    """
    try:
        # Validate file extension
        if not file.filename.endswith(('.csv', '.xlsx', '.xls')):
            raise HTTPException(
                status_code=400,
                detail="Invalid file format. Only CSV and Excel files are allowed."
            )
        
        # Read file
        contents = await file.read()
        
        if file.filename.endswith('.csv'):
            df = pd.read_csv(io.BytesIO(contents))
        else:
            df = pd.read_excel(io.BytesIO(contents))
        
        # Validate required columns
        required_cols = ['location_name', 'latitude', 'longitude']
        metal_cols = ['arsenic', 'cadmium', 'chromium', 'copper', 'lead', 
                     'mercury', 'nickel', 'zinc', 'iron', 'manganese']
        
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            raise HTTPException(
                status_code=400,
                detail=f"Missing required columns: {missing_cols}"
            )
        
        # Process each row
        processed_count = 0
        errors = []
        
        for idx, row in df.iterrows():
            try:
                # Generate sample ID
                sample_id = f"HMPI-{uuid.uuid4().hex[:8]}"
                
                # Extract metal concentrations
                metal_concentrations = {}
                for metal in metal_cols:
                    if metal in df.columns and pd.notna(row[metal]):
                        metal_concentrations[metal] = float(row[metal])
                
                # Create raw sample document
                raw_sample = {
                    "sample_id": sample_id,
                    "location_name": row['location_name'],
                    "latitude": float(row['latitude']),
                    "longitude": float(row['longitude']),
                    "sample_date": row.get('sample_date', datetime.utcnow()),
                    "depth_meters": float(row['depth_meters']) if 'depth_meters' in df.columns and pd.notna(row['depth_meters']) else None,
                    "water_source": row.get('water_source', 'Unknown'),
                    "ph": float(row['ph']) if 'ph' in df.columns and pd.notna(row['ph']) else None,
                    "tds": float(row['tds']) if 'tds' in df.columns and pd.notna(row['tds']) else None,
                    "temperature": float(row['temperature']) if 'temperature' in df.columns and pd.notna(row['temperature']) else None,
                    "uploaded_by": "system",
                    "upload_date": datetime.utcnow(),
                    **metal_concentrations
                }
                
                # Insert raw sample
                await db_ops.insert_raw_sample(raw_sample)
                
                # Calculate HMPI
                indices = hmpi_calculator.calculate_all_indices(metal_concentrations)
                
                # Create processed result document
                processed_result = {
                    "sample_id": sample_id,
                    "location_name": row['location_name'],
                    "latitude": float(row['latitude']),
                    "longitude": float(row['longitude']),
                    "hmpi": indices["hmpi"],
                    "hei": indices["hei"]["value"],
                    "cd": indices["cd"]["value"],
                    "risk_level": indices["risk_assessment"]["risk_level"],
                    "health_risk_score": indices["hmpi"]["hmpi_value"],
                    "metals_of_concern": [m["metal"] for m in indices["risk_assessment"]["metals_of_concern"]],
                    "treatment_required": indices["risk_assessment"]["treatment_required"],
                    "recommended_actions": hmpi_calculator.get_recommendations(indices),
                    "calculated_date": datetime.utcnow(),
                    "calculation_version": "1.0"
                }
                
                # Insert processed result
                await db_ops.insert_processed_result(processed_result)
                
                # Update location stats
                await db_ops.update_location_stats(
                    location_name=row['location_name'],
                    stats={
                        "latitude": float(row['latitude']),
                        "longitude": float(row['longitude']),
                        "latest_sample_date": datetime.utcnow()
                    }
                )
                
                processed_count += 1
                
            except Exception as e:
                errors.append(f"Row {idx}: {str(e)}")
                logger.error(f"Error processing row {idx}: {e}")
        
        return {
            "success": True,
            "message": f"Processed {processed_count} samples",
            "total_rows": len(df),
            "processed": processed_count,
            "errors": errors if errors else None
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading dataset: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/template")
async def download_template():
    """Download CSV template for dataset upload"""
    template = {
        "location_name": ["Delhi", "Mumbai"],
        "latitude": [28.6139, 19.0760],
        "longitude": [77.2090, 72.8777],
        "sample_date": ["2024-01-01", "2024-01-02"],
        "depth_meters": [20, 25],
        "water_source": ["Borewell", "Hand Pump"],
        "arsenic": [12.5, 8.3],
        "cadmium": [2.1, 1.5],
        "chromium": [45.0, 38.2],
        "copper": [1500, 1200],
        "lead": [11.2, 9.8],
        "mercury": [4.5, 3.2],
        "nickel": [55.0, 48.0],
        "zinc": [2500, 2200],
        "iron": [250, 200],
        "manganese": [350, 300],
        "ph": [7.2, 7.5],
        "tds": [450, 520],
        "temperature": [25.5, 26.2]
    }
    
    return {"template": template}
