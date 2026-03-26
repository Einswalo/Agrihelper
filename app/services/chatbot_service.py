"""AI Chatbot Service - Supports both OpenAI and Ollama (Local LLM)"""
import openai
import requests
import logging
from typing import Optional
from config.settings import settings

logger = logging.getLogger(__name__)

# Try to use OpenAI
try:
    openai.api_key = settings.openai_api_key if settings.openai_api_key != "sk-test-placeholder" else None
    HAS_OPENAI = openai.api_key is not None
except:
    HAS_OPENAI = False


class ChatbotService:
    """Handle AI-powered farming advice via OpenAI or Ollama"""
    
    def __init__(self):
        self.model = "gpt-3.5-turbo"
        self.max_tokens = 150
        self.ollama_url = "http://localhost:11434/api/generate"
        self.ollama_model = "llama2"
        self.use_ollama = self._check_ollama()
        
        if self.use_ollama:
            logger.info("✓ Using LOCAL Ollama AI (completely FREE!)")
        elif HAS_OPENAI:
            logger.info("✓ Using OpenAI API")
        else:
            logger.warning("⚠️ No AI configured. Using basic responses.")
    
    def _check_ollama(self) -> bool:
        """Check if Ollama is running"""
        try:
            response = requests.get(
                "http://localhost:11434/api/tags",
                timeout=2
            )
            if response.status_code == 200:
                return True
        except:
            pass
        return False
    
    SYSTEM_PROMPT = """You are an intelligent agricultural advisor assistant that helps farmers with farming knowledge, practices, and advice. 
    You provide helpful, practical agricultural guidance via SMS messages (keep responses concise, under 160 characters when possible).
    You should be friendly, supportive, and use simple language. Focus on practical farming tips relevant to the farmer's location and crops."""
    
    def get_farming_advice(self, user_message: str, farmer_context: str = "", language: str = "en") -> str:
        """
        Get AI-powered farming advice 
        Uses LOCAL Ollama (FREE) or OpenAI API
        
        Args:
            user_message: User's question or request
            farmer_context: Additional context about the farmer
            language: Target language code (en, sn, nd)
            
        Returns:
            AI-generated response
        """
        try:
            # Use Ollama if available (completely free & local)
            if self.use_ollama:
                return self._get_ollama_advice(user_message, farmer_context, language)
            
            # Fallback to OpenAI if configured
            if HAS_OPENAI:
                return self._get_openai_advice(user_message, farmer_context, language)
            
            # Fallback to basic response
            return self._get_basic_advice(user_message, farmer_context)
            
        except Exception as e:
            logger.error(f"Error getting farming advice: {str(e)}")
            return "I'm having trouble right now. Please try again later."
    
    def _get_ollama_advice(self, user_message: str, farmer_context: str, language: str) -> str:
        """Get advice from local Ollama model (FREE)"""
        try:
            prompt = f"""{self.SYSTEM_PROMPT}

Farmer context: {farmer_context}

User question: {user_message}

Respond with practical farming advice in {language.upper()} that is helpful and actionable."""
            
            response = requests.post(
                self.ollama_url,
                json={
                    "model": self.ollama_model,
                    "prompt": prompt,
                    "stream": False,
                    "temperature": 0.7
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                advice = result.get("response", "").strip()
                logger.info(f"Ollama advice generated: {user_message[:50]}...")
                return advice if advice else "Please try asking a more specific farming question."
            else:
                logger.warning(f"Ollama error: {response.status_code}")
                return "Connection issue with AI. Please try again."
                
        except requests.exceptions.Timeout:
            logger.error("Ollama request timed out")
            return "AI is taking too long to respond. Please try a shorter question."
        except Exception as e:
            logger.error(f"Ollama error: {str(e)}")
            return "I'm having trouble accessing the AI. Please try again later."
    
    def _get_openai_advice(self, user_message: str, farmer_context: str, language: str) -> str:
        """Get advice from OpenAI API"""
        try:
            from app.services.translation_service import get_language_prompt
            
            system_message = get_language_prompt(language)
            if farmer_context:
                system_message += f"\n\nFarmer context: {farmer_context}"
            
            if language != "en":
                system_message += f"\n\nRespond in {language.upper()} language only."
            
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": user_message}
                ],
                max_tokens=self.max_tokens,
                temperature=0.7
            )
            
            advice = response.choices[0].message.content.strip()
            logger.info(f"OpenAI advice generated in {language}: {user_message[:50]}...")
            return advice
            
        except Exception as e:
            logger.error(f"OpenAI error: {str(e)}")
            return "I'm having trouble accessing OpenAI. Please try again later."
    
    def _get_basic_advice(self, user_message: str, farmer_context: str) -> str:
        """Fallback basic advice when no AI is available"""
        message_lower = user_message.lower()
        
        basic_tips = {
            "water": "💧 Water your crops regularly during dry seasons. Early morning is best to avoid evaporation.",
            "rain": "🌧️ Heavy rain coming? Let drainage systems prepare. Water your crops before heavy rain.",
            "pest": "🐛 For pests: Use organic methods first. Neem oil spray works well for many insects.",
            "soil": "🌱 Healthy soil is key! Add compost regularly to improve fertility.",
            "temperature": "🌡️ Monitor temperature changes. Different crops thrive in different conditions.",
            "disease": "🏥 Crop disease? Isolate affected plants and remove infected parts immediately.",
            "fertilizer": "🧪 Use organic fertilizer where possible. Manure works great for most crops.",
            "yield": "📈 To improve yield: Use quality seeds, proper spacing, and regular weeding.",
        }
        
        for keyword, tip in basic_tips.items():
            if keyword in message_lower:
                return tip
        
        return "I don't have a specific answer, but remember: good soil, proper water, and healthy plants lead to good harvest!"
    
    def parse_intent(self, message: str, language: str = "en") -> str:
        """Determine the intent of the user's message"""
        try:
            message_lower = message.lower()
            
            # Quick keyword-based intent detection
            if any(word in message_lower for word in ["weather", "rain", "temperature", "wind", "storm"]):
                return "weather"
            elif any(word in message_lower for word in ["pest", "insect", "bug", "disease", "leaf"]):
                return "pest"
            elif any(word in message_lower for word in ["fertilizer", "manure", "compost", "soil", "nutrients"]):
                return "fertilizer"
            elif any(word in message_lower for word in ["water", "irrigation", "drought"]):
                return "crop_advice"
            elif any(word in message_lower for word in ["yield", "harvest", "production", "grow"]):
                return "crop_advice"
            else:
                return "general_help"
                
        except Exception as e:
            logger.error(f"Error parsing intent: {str(e)}")
            return "general_help"


# Global chatbot service instance
chatbot_service = ChatbotService()

