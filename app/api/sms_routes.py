"""SMS Routes for handling incoming and outgoing messages"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc
from pydantic import BaseModel
from app.models.database import get_db
from app.models.schemas import Message
from app.services.sms_service import sms_service
from app.services.chatbot_service import chatbot_service
from app.services.farmer_service import farmer_service
from app.services.weather_service import weather_service
from app.services.translation_service import translation_service, LANGUAGE_NAMES
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/sms", tags=["sms"])


class SMSRequest(BaseModel):
    """Request model for sending SMS"""
    phone_number: str
    message: str
    language: str = "en"


class WebhookData(BaseModel):
    """Incoming SMS webhook data"""
    From: str
    To: str
    Body: str
    MessageSid: str
    Timestamp: str


class TranslateRequest(BaseModel):
    """Request model for translating messages"""

    message: str
    target_language: str
    source_language: str = "en"


@router.post("/webhook")
async def incoming_sms_webhook(data: dict, db: Session = Depends(get_db)):
    """
    Handle incoming SMS webhook from Twilio
    
    This endpoint receives incoming SMS messages from farmers
    and processes them using the chatbot service with language support.
    """
    try:
        # Parse incoming SMS
        parsed_sms = sms_service.parse_incoming_sms(data)
        farmer_phone = parsed_sms["from_number"]
        message_content = parsed_sms["message"]
        
        logger.info(f"Received SMS from {farmer_phone}: {message_content}")
        
        # Get or create farmer
        farmer = farmer_service.get_farmer_by_phone(db, farmer_phone)
        if not farmer:
            farmer = farmer_service.create_farmer(
                db,
                phone_number=farmer_phone,
                name="Unknown",
                location="Unknown",
                crops="General"
            )
        
        # Get farmer's language preference
        farmer_language = farmer.language if hasattr(farmer, 'language') else "en"
        if not farmer_language:
            farmer_language = "en"
        
        # Detect language of incoming message
        detected_language = await translation_service.detect_language(message_content)
        
        # If detected language differs from farmer's preference, update it
        if detected_language != farmer_language:
            farmer_service.update_farmer(db, farmer.id, language=detected_language)
            farmer_language = detected_language
        
        # Determine intent and get response in farmer's language
        intent = chatbot_service.parse_intent(message_content, farmer_language)
        
        # Get AI-powered advice in farmer's language
        farmer_context = f"Crops: {farmer.crops}, Location: {farmer.location}"
        response_text = chatbot_service.get_farming_advice(message_content, farmer_context, farmer_language)
        
        # For weather-related queries, add real weather data
        if intent == "weather":
            latitude, longitude = weather_service.get_coordinates(farmer.location or "Harare, Zimbabwe")
            weather_data = weather_service.get_current_weather(latitude, longitude)
            recommendations = weather_service.get_crop_recommendations(
                weather_data,
                [c for c in (farmer.crops or "").split(",") if c.strip()]
            )
            if recommendations:
                recommendations_text = " | ".join(recommendations[:2])
                # Translate recommendations to farmer's language
                if farmer_language != "en":
                    recommendations_text = await translation_service.translate(recommendations_text, farmer_language, "en")
                response_text += "\n" + recommendations_text
        
        # Send response via SMS
        sms_result = sms_service.send_sms(farmer_phone, response_text)

        # Log incoming and outgoing messages
        db.add(Message(
            farmer_id=farmer.id,
            phone_number=farmer_phone,
            message_type="incoming",
            content=message_content,
            response=response_text,
        ))
        db.add(Message(
            farmer_id=farmer.id,
            phone_number=farmer_phone,
            message_type="outgoing",
            content=response_text,
            response=None,
        ))
        db.commit()
        
        return {
            "status": "success",
            "message": "SMS processed",
            "intent": intent,
            "language": farmer_language,
            "sms_status": sms_result
        }
        
    except Exception as e:
        logger.error(f"Error processing SMS webhook: {str(e)}")
        return {"status": "error", "message": str(e)}


@router.post("/send")
async def send_sms(sms_request: SMSRequest, db: Session = Depends(get_db)):
    """
    Send SMS to a farmer
    
    This endpoint allows sending SMS messages to farmers.
    If language is specified, the message will be translated to that language.
    If not specified, it will use the farmer's preferred language.
    """
    try:
        # Get farmer to check language preference
        farmer = farmer_service.get_farmer_by_phone(db, sms_request.phone_number)
        
        # Determine target language
        target_language = sms_request.language
        if target_language == "auto" and farmer:
            target_language = farmer.language if hasattr(farmer, 'language') else "en"
        elif target_language == "auto":
            target_language = "en"
        
        message = sms_request.message
        
        # Translate if needed
        if target_language != "en":
            message = await translation_service.translate(message, target_language, "en")
        
        result = sms_service.send_sms(sms_request.phone_number, message)
        
        if result["status"] == "success":
            if farmer:
                db.add(Message(
                    farmer_id=farmer.id,
                    phone_number=sms_request.phone_number,
                    message_type="outgoing",
                    content=message,
                    response=None,
                ))
                db.commit()
            return {
                "status": "success",
                "message_sid": result["sid"],
                "language_sent": target_language,
                "message": message
            }
        else:
            raise HTTPException(status_code=400, detail=result["message"])
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending SMS: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/messages/{farmer_id}")
async def get_farmer_messages(farmer_id: int, db: Session = Depends(get_db)):
    """Get message history for a farmer"""
    farmer = farmer_service.get_farmer_by_id(db, farmer_id)
    if not farmer:
        raise HTTPException(status_code=404, detail="Farmer not found")

    messages = (
        db.query(Message)
        .filter(Message.farmer_id == farmer_id)
        .order_by(desc(Message.created_at))
        .limit(100)
        .all()
    )
    return {
        "farmer_id": farmer_id,
        "messages": [
            {
                "id": msg.id,
                "phone_number": msg.phone_number,
                "message_type": msg.message_type,
                "content": msg.content,
                "response": msg.response,
                "created_at": msg.created_at.isoformat() if msg.created_at else None,
            }
            for msg in messages
        ],
    }


@router.get("/languages")
async def get_supported_languages():
    """Get list of supported languages for SMS"""
    return {
        "supported_languages": {
            "en": "English",
            "sn": "Shona (ChiShona)",
            "nd": "Ndebele (isiNdebele)"
        },
        "description": "AgriHelper supports farming advice in English, Shona, and Ndebele"
    }


@router.post("/set-language/{phone_number}")
async def set_farmer_language(phone_number: str, language: str, db: Session = Depends(get_db)):
    """
    Set language preference for a farmer
    
    Args:
        phone_number: Farmer's phone number
        language: Language code (en, sn, nd)
    """
    try:
        if language not in ["en", "sn", "nd"]:
            raise HTTPException(status_code=400, detail="Unsupported language. Use 'en', 'sn', or 'nd'")
        
        farmer = farmer_service.get_farmer_by_phone(db, phone_number)
        if not farmer:
            raise HTTPException(status_code=404, detail="Farmer not found")
        
        farmer_service.update_farmer(db, farmer.id, language=language)
        
        return {
            "status": "success",
            "message": f"Language preference set to {LANGUAGE_NAMES.get(language, language)}",
            "farmer_id": farmer.id,
            "language": language
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error setting language: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/translate")
async def translate_message(req: TranslateRequest):
    """
    Translate a message to target language (utility endpoint)
    
    Args:
        req.message: Message to translate
        req.target_language: Target language code (sn, nd)
        req.source_language: Source language code (default: en)
    
    Returns:
        Translated message
    """
    try:
        message = req.message
        target_language = req.target_language
        source_language = req.source_language

        if target_language not in ["en", "sn", "nd"]:
            raise HTTPException(status_code=400, detail="Unsupported language. Use 'en', 'sn', or 'nd'")
        
        translated = await translation_service.translate(message, target_language, source_language)
        
        return {
            "original_message": message,
            "translated_message": translated,
            "source_language": LANGUAGE_NAMES.get(source_language, source_language),
            "target_language": LANGUAGE_NAMES.get(target_language, target_language)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error translating message: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
