"""Language Translation Service"""
from googletrans import Translator
import inspect
import logging

logger = logging.getLogger(__name__)

# Language codes mapping
LANGUAGE_CODES = {
    "english": "en",
    "shona": "sn",
    "ndebele": "nd",
    "en": "en",
    "sn": "sn",
    "nd": "nd"
}

LANGUAGE_NAMES = {
    "en": "English",
    "sn": "Shona",
    "nd": "Ndebele"
}


class TranslationService:
    """Handle translation between languages"""
    
    def __init__(self):
        self.translator = Translator()
        self.supported_languages = ["en", "sn", "nd"]
    
    async def translate(self, text: str, target_language: str, source_language: str = "en") -> str:
        """
        Translate text to target language
        
        Args:
            text: Text to translate
            target_language: Target language code (en, sn, nd)
            source_language: Source language code (default: en)
            
        Returns:
            Translated text
        """
        try:
            if target_language == source_language or target_language == "en":
                return text
            
            # Normalize language codes
            target_lang = LANGUAGE_CODES.get(target_language.lower(), target_language)
            source_lang = LANGUAGE_CODES.get(source_language.lower(), source_language)
            
            if target_lang not in self.supported_languages:
                logger.warning(f"Unsupported language: {target_lang}, returning original text")
                return text
            
            result = self.translator.translate(text, src_language=source_lang, dest_language=target_lang)
            # googletrans can return either a dict (sync) or a coroutine (async-like)
            if inspect.isawaitable(result):
                result = await result
            translated_text = result['text'] if isinstance(result, dict) else getattr(result, "text", text)
            
            logger.info(f"Translated to {target_lang}: {text[:50]}...")
            return translated_text
            
        except Exception as e:
            logger.error(f"Translation error: {str(e)}")
            return text
    
    async def detect_language(self, text: str) -> str:
        """
        Detect the language of input text
        
        Args:
            text: Text to detect language for
            
        Returns:
            Language code (en, sn, nd) or 'en' if detection fails
        """
        try:
            result = self.translator.detect(text)
            if inspect.isawaitable(result):
                result = await result
            detected = result['language'] if isinstance(result, dict) else getattr(result, "language", None)
            
            # Map to our supported languages
            if detected in self.supported_languages:
                return detected
            
            return "en"  # Default to English
            
        except Exception as e:
            logger.error(f"Language detection error: {str(e)}")
            return "en"


# Global translation service
translation_service = TranslationService()


def get_language_prompt(language: str) -> str:
    """Get system prompt in specific language"""
    
    prompts = {
        "en": """You are an intelligent agricultural advisor assistant that helps farmers with farming knowledge, 
practices, and advice. Provide helpful, practical agricultural guidance via SMS messages (keep responses concise, 
under 160 characters when possible). Be friendly, supportive, and use simple language.""",
        
        "sn": """Muri mushandiri wezvehete rezvinhu zvukiridzo. Unobatsira vashandi veminda nezvemhando dzeugano, 
maitiro ezvirimwa uye zano. Ipai mazano ane shanduko, achiriiko, nezvemhando dzeugano mukati mesms (chengetai 
kuti mashoko abe machimuka, cheshire 160 characters). Vei veshirikidzo, mushandiri norusununguko.""",
        
        "nd": """Ungumulusi womuntu okwazi ngokukhuluma ngokusikhwela nokunethezeka kwamaqembu abantu abashaya 
izindlela. Ungisize emasikweni ekulimo ngemithombo yokwazi, inkqubo yokwazi nezemithombo yekulimo. Nikezela 
ngekhomba elinobatho, elinembile, neluhlelo lokuzwela umuntu ku-SMS (gcwalisa ukulungele, kuthi 160 izinhlamvu). 
Babe ngubonisane, nomsebenzisi nokuvulela."""
    }
    
    return prompts.get(language, prompts["en"])
