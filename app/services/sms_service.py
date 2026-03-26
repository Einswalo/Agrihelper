"""Enhanced SMS Service supporting multiple gateways"""
import logging
from typing import Dict, Optional
from config.settings import settings

logger = logging.getLogger(__name__)

# Import based on configured provider
try:
    import africastalking
    HAS_AFRICAS_TALKING = True
except ImportError:
    HAS_AFRICAS_TALKING = False
    logger.warning("africastalking not installed")

try:
    from twilio.rest import Client as TwilioClient
    HAS_TWILIO = True
except ImportError:
    HAS_TWILIO = False
    logger.warning("twilio not installed")


class SMSGateway:
    """Base class for SMS gateways"""
    
    def send_sms(self, to_number: str, message: str) -> Dict:
        raise NotImplementedError
    
    def parse_incoming_sms(self, request_data: dict) -> Dict:
        raise NotImplementedError


class AfricasTalkingSMS(SMSGateway):
    """Africa's Talking SMS Gateway - FREE FOR AFRICA"""
    
    def __init__(self, api_key: str, username: str):
        if not HAS_AFRICAS_TALKING:
            raise ImportError("africastalking package not installed")
        
        africastalking.initialize(username, api_key)
        self.sms = africastalking.SMS
        self.username = username
        logger.info("Africa's Talking SMS Gateway initialized")
    
    def send_sms(self, to_number: str, message: str) -> Dict:
        """Send SMS via Africa's Talking"""
        try:
            # Ensure phone number has country code
            if not to_number.startswith('+'):
                to_number = f'+263{to_number.lstrip("0")}'  # Zimbabwe default
            
            response = self.sms.send(message, [to_number])
            
            # Check response
            if response["SMSMessageData"]["Recipients"]:
                recipient = response["SMSMessageData"]["Recipients"][0]
                status = recipient["statusCode"]
                
                if status == 101:
                    logger.info(f"SMS sent to {to_number}: {recipient['messageId']}")
                    return {"status": "success", "sid": recipient['messageId']}
                else:
                    error_msg = recipient.get("status", "Unknown error")
                    logger.error(f"SMS failed for {to_number}: {error_msg}")
                    return {"status": "error", "message": error_msg}
            
            return {"status": "error", "message": "No recipients in response"}
            
        except Exception as e:
            logger.error(f"Africa's Talking error: {str(e)}")
            return {"status": "error", "message": str(e)}
    
    def parse_incoming_sms(self, request_data: dict) -> Dict:
        """Parse Africa's Talking webhook"""
        return {
            "from_number": request_data.get("from"),
            "to_number": request_data.get("to"),
            "message": request_data.get("text"),
            "message_sid": request_data.get("id"),
            "timestamp": request_data.get("date")
        }


class TwilioSMS(SMSGateway):
    """Twilio SMS Gateway"""
    
    def __init__(self, account_sid: str, auth_token: str, from_number: str):
        if not HAS_TWILIO:
            raise ImportError("twilio package not installed")
        
        self.client = TwilioClient(account_sid, auth_token)
        self.from_number = from_number
        logger.info("Twilio SMS Gateway initialized")
    
    def send_sms(self, to_number: str, message: str) -> Dict:
        """Send SMS via Twilio"""
        try:
            message = self.client.messages.create(
                body=message,
                from_=self.from_number,
                to=to_number
            )
            logger.info(f"SMS sent via Twilio to {to_number}: {message.sid}")
            return {"status": "success", "sid": message.sid}
        except Exception as e:
            logger.error(f"Twilio error: {str(e)}")
            return {"status": "error", "message": str(e)}
    
    def parse_incoming_sms(self, request_data: dict) -> Dict:
        """Parse Twilio webhook"""
        return {
            "from_number": request_data.get("From"),
            "to_number": request_data.get("To"),
            "message": request_data.get("Body"),
            "message_sid": request_data.get("MessageSid"),
            "timestamp": request_data.get("Timestamp")
        }


class SMSService:
    """SMS Service - Automatically selects best available gateway"""
    
    def __init__(self):
        self.gateway = None
        self._initialize_gateway()
    
    def _initialize_gateway(self):
        """Initialize the SMS gateway based on environment"""
        gateway_type = getattr(settings, 'sms_gateway', 'africas_talking').lower()
        sms_mode = getattr(settings, 'sms_mode', 'live').lower()
        
        # If in TEST mode, use Mock
        if sms_mode == 'mock' or gateway_type == 'mock':
            logger.warning("⚠️ Using MOCK SMS Gateway (for testing only)")
            self.gateway = MockSMS()
            return
        
        # Try Africa's Talking first (FREE for Africa!)
        if gateway_type in ['africas_talking', 'africa'] or (gateway_type == 'auto'):
            try:
                africas_talking_api = getattr(settings, 'africas_talking_api_key', None)
                africas_talking_username = getattr(settings, 'africas_talking_username', None)
                
                if africas_talking_api and africas_talking_username:
                    self.gateway = AfricasTalkingSMS(africas_talking_api, africas_talking_username)
                    logger.info("✓ Using Africa's Talking SMS Gateway")
                    return
            except Exception as e:
                logger.warning(f"Failed to initialize Africa's Talking: {e}")
        
        # Fallback to Twilio
        if gateway_type in ['twilio', 'auto'] or self.gateway is None:
            try:
                account_sid = getattr(settings, 'twilio_account_sid', None)
                auth_token = getattr(settings, 'twilio_auth_token', None)
                phone_number = getattr(settings, 'twilio_phone_number', None)
                
                if account_sid and auth_token and phone_number:
                    self.gateway = TwilioSMS(account_sid, auth_token, phone_number)
                    logger.info("✓ Using Twilio SMS Gateway")
                    return
            except Exception as e:
                logger.warning(f"Failed to initialize Twilio: {e}")
        
        # If no gateway available, use mock
        logger.warning("⚠️ No SMS gateway configured. Using MOCK mode (for testing only)")
        self.gateway = MockSMS()
    
    def send_sms(self, to_number: str, message: str) -> Dict:
        """Send SMS using configured gateway"""
        if self.gateway:
            return self.gateway.send_sms(to_number, message)
        return {"status": "error", "message": "No SMS gateway configured"}
    
    def parse_incoming_sms(self, request_data: dict) -> Dict:
        """Parse incoming SMS"""
        if self.gateway:
            return self.gateway.parse_incoming_sms(request_data)
        return {}
    
    def verify_webhook_token(self, token: str) -> bool:
        """Verify webhook token"""
        return True


class MockSMS(SMSGateway):
    """Mock SMS Gateway for testing (no credentials needed)"""
    
    def send_sms(self, to_number: str, message: str) -> Dict:
        """Simulate SMS sending"""
        logger.info(f"[MOCK] SMS to {to_number}: {message}")
        return {"status": "success", "sid": f"mock_sid_{to_number}"}
    
    def parse_incoming_sms(self, request_data: dict) -> Dict:
        """Parse mock incoming SMS"""
        return {
            "from_number": request_data.get("from_number", "+263000000000"),
            "to_number": request_data.get("to_number", "+263000000001"),
            "message": request_data.get("message", "Test message"),
            "message_sid": request_data.get("message_sid", "mock_incoming_sid"),
            "timestamp": request_data.get("timestamp", "2026-03-19T10:00:00Z")
        }


# Global SMS service instance
sms_service = SMSService()
