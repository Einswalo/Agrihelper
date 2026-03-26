"""SQLAlchemy Database Models"""
from sqlalchemy import Column, String, Integer, DateTime, Boolean
from datetime import datetime
from app.models.database import Base


class Farmer(Base):
    """Farmer Profile Model"""
    __tablename__ = "farmers"
    
    id = Column(Integer, primary_key=True, index=True)
    phone_number = Column(String, unique=True, index=True)
    name = Column(String, index=True)
    location = Column(String)
    crops = Column(String)  # JSON or comma-separated
    language = Column(String, default="en")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Message(Base):
    """SMS Message Log Model"""
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    farmer_id = Column(Integer, index=True)
    phone_number = Column(String)
    message_type = Column(String)  # incoming, outgoing
    content = Column(String)
    response = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class FarmingTip(Base):
    """Farming Tips and Knowledge Base Model"""
    __tablename__ = "farming_tips"
    
    id = Column(Integer, primary_key=True, index=True)
    category = Column(String)  # weather, crops, pests, etc.
    content = Column(String)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
