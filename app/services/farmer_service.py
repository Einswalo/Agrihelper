"""Farmer Service for Profile Management"""
from sqlalchemy.orm import Session
from app.models.schemas import Farmer
import logging

logger = logging.getLogger(__name__)


class FarmerService:
    """Handle farmer profile operations"""
    
    @staticmethod
    def create_farmer(db: Session, phone_number: str, name: str, location: str, crops: str, language: str = "en") -> Farmer:
        """Create a new farmer profile"""
        try:
            farmer = Farmer(
                phone_number=phone_number,
                name=name,
                location=location,
                crops=crops,
                language=language
            )
            db.add(farmer)
            db.commit()
            db.refresh(farmer)
            logger.info(f"Created farmer: {phone_number} (language: {language})")
            return farmer
        except Exception as e:
            db.rollback()
            logger.error(f"Error creating farmer: {str(e)}")
            raise
    
    @staticmethod
    def get_farmer_by_phone(db: Session, phone_number: str) -> Farmer:
        """Get farmer by phone number"""
        return db.query(Farmer).filter(Farmer.phone_number == phone_number).first()
    
    @staticmethod
    def get_farmer_by_id(db: Session, farmer_id: int) -> Farmer:
        """Get farmer by ID"""
        return db.query(Farmer).filter(Farmer.id == farmer_id).first()
    
    @staticmethod
    def update_farmer(db: Session, farmer_id: int, **kwargs) -> Farmer:
        """Update farmer profile"""
        try:
            farmer = db.query(Farmer).filter(Farmer.id == farmer_id).first()
            if farmer:
                for key, value in kwargs.items():
                    if hasattr(farmer, key):
                        setattr(farmer, key, value)
                db.commit()
                db.refresh(farmer)
                logger.info(f"Updated farmer: {farmer_id}")
            return farmer
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating farmer: {str(e)}")
            raise
    
    @staticmethod
    def list_farmers(db: Session, skip: int = 0, limit: int = 100) -> list:
        """List all farmers with pagination"""
        return db.query(Farmer).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_all_active_farmers(db: Session) -> list:
        """Get all active farmers for broadcasts"""
        return db.query(Farmer).filter(Farmer.is_active == True).all()


farmer_service = FarmerService()
