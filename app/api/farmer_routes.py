"""Farmer Management Routes"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.models.database import get_db
from app.services.farmer_service import farmer_service
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/farmers", tags=["farmers"])


class FarmerCreate(BaseModel):
    """Request model for creating a farmer"""
    phone_number: str
    name: str
    location: str
    crops: str
    language: str = "en"  # Default to English (en, sn for Shona, nd for Ndebele)


class FarmerUpdate(BaseModel):
    """Request model for updating a farmer"""
    name: str = None
    location: str = None
    crops: str = None
    language: str = None


class FarmerResponse(BaseModel):
    """Response model for farmer data"""
    id: int
    phone_number: str
    name: str
    location: str
    crops: str
    language: str
    is_active: bool
    
    class Config:
        from_attributes = True


@router.get("/", response_model=list[FarmerResponse])
async def list_farmers(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get list of all farmers"""
    farmers = farmer_service.list_farmers(db, skip=skip, limit=limit)
    return farmers


@router.post("/", response_model=FarmerResponse)
async def create_farmer(farmer_data: FarmerCreate, db: Session = Depends(get_db)):
    """Create a new farmer profile with language preference"""
    try:
        # Check if farmer already exists
        existing = farmer_service.get_farmer_by_phone(db, farmer_data.phone_number)
        if existing:
            raise HTTPException(status_code=400, detail="Farmer already exists")
        
        # Validate language
        if farmer_data.language not in ["en", "sn", "nd"]:
            raise HTTPException(status_code=400, detail="Invalid language. Use 'en' (English), 'sn' (Shona), or 'nd' (Ndebele)")
        
        farmer = farmer_service.create_farmer(
            db,
            phone_number=farmer_data.phone_number,
            name=farmer_data.name,
            location=farmer_data.location,
            crops=farmer_data.crops,
            language=farmer_data.language
        )
        return farmer
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating farmer: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{farmer_id}", response_model=FarmerResponse)
async def get_farmer(farmer_id: int, db: Session = Depends(get_db)):
    """Get farmer details by ID"""
    farmer = farmer_service.get_farmer_by_id(db, farmer_id)
    if not farmer:
        raise HTTPException(status_code=404, detail="Farmer not found")
    return farmer


@router.put("/{farmer_id}", response_model=FarmerResponse)
async def update_farmer(farmer_id: int, farmer_data: FarmerUpdate, db: Session = Depends(get_db)):
    """Update farmer profile"""
    try:
        # Check if farmer exists
        farmer = farmer_service.get_farmer_by_id(db, farmer_id)
        if not farmer:
            raise HTTPException(status_code=404, detail="Farmer not found")
        
        # Update only provided fields
        update_data = farmer_data.dict(exclude_unset=True)
        updated_farmer = farmer_service.update_farmer(db, farmer_id, **update_data)
        return updated_farmer
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating farmer: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{farmer_id}")
async def deactivate_farmer(farmer_id: int, db: Session = Depends(get_db)):
    """Deactivate a farmer account"""
    try:
        farmer = farmer_service.get_farmer_by_id(db, farmer_id)
        if not farmer:
            raise HTTPException(status_code=404, detail="Farmer not found")
        
        farmer_service.update_farmer(db, farmer_id, is_active=False)
        return {"status": "success", "message": "Farmer deactivated"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deactivating farmer: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
