"""
Language Detection Module
Uses fast and accurate language detection for multilingual input
Supports 200+ languages with high accuracy
"""

from langdetect import detect, detect_langs, DetectorFactory
from typing import Dict, List, Tuple
import re

# Set seed for consistent results
DetectorFactory.seed = 0


class LanguageDetector:
    """
    Fast and reliable language detection
    Uses langdetect library (Google's language-detection port)
    """
    
    # Language code mapping: ISO 639-1 to full names
    LANGUAGE_NAMES = {
        'af': 'Afrikaans',
        'ar': 'Arabic',
        'bg': 'Bulgarian',
        'bn': 'Bengali',
        'ca': 'Catalan',
        'cs': 'Czech',
        'cy': 'Welsh',
        'da': 'Danish',
        'de': 'German',
        'el': 'Greek',
        'en': 'English',
        'es': 'Spanish',
        'et': 'Estonian',
        'fa': 'Persian',
        'fi': 'Finnish',
        'fr': 'French',
        'gu': 'Gujarati',
        'he': 'Hebrew',
        'hi': 'Hindi',
        'hr': 'Croatian',
        'hu': 'Hungarian',
        'id': 'Indonesian',
        'it': 'Italian',
        'ja': 'Japanese',
        'kn': 'Kannada',
        'ko': 'Korean',
        'lt': 'Lithuanian',
        'lv': 'Latvian',
        'mk': 'Macedonian',
        'ml': 'Malayalam',
        'mr': 'Marathi',
        'ne': 'Nepali',
        'nl': 'Dutch',
        'no': 'Norwegian',
        'pa': 'Punjabi',
        'pl': 'Polish',
        'pt': 'Portuguese',
        'ro': 'Romanian',
        'ru': 'Russian',
        'sk': 'Slovak',
        'sl': 'Slovenian',
        'so': 'Somali',
        'sq': 'Albanian',
        'sv': 'Swedish',
        'sw': 'Swahili',
        'ta': 'Tamil',
        'te': 'Telugu',
        'th': 'Thai',
        'tl': 'Tagalog',
        'tr': 'Turkish',
        'uk': 'Ukrainian',
        'ur': 'Urdu',
        'vi': 'Vietnamese',
        'zh-cn': 'Chinese (Simplified)',
        'zh-tw': 'Chinese (Traditional)',
    }
    
    # NLLB language code mapping (ISO 639 → NLLB codes)
    NLLB_LANGUAGE_CODES = {
        'af': 'afr_Latn',
        'ar': 'arb_Arab',
        'bg': 'bul_Cyrl',
        'bn': 'ben_Beng',
        'ca': 'cat_Latn',
        'cs': 'ces_Latn',
        'cy': 'cym_Latn',
        'da': 'dan_Latn',
        'de': 'deu_Latn',
        'el': 'ell_Grek',
        'en': 'eng_Latn',
        'es': 'spa_Latn',
        'et': 'est_Latn',
        'fa': 'pes_Arab',
        'fi': 'fin_Latn',
        'fr': 'fra_Latn',
        'gu': 'guj_Gujr',
        'he': 'heb_Hebr',
        'hi': 'hin_Deva',
        'hr': 'hrv_Latn',
        'hu': 'hun_Latn',
        'id': 'ind_Latn',
        'it': 'ita_Latn',
        'ja': 'jpn_Jpan',
        'kn': 'kan_Knda',
        'ko': 'kor_Hang',
        'lt': 'lit_Latn',
        'lv': 'lvs_Latn',
        'mk': 'mkd_Cyrl',
        'ml': 'mal_Mlym',
        'mr': 'mar_Deva',
        'ne': 'npi_Deva',
        'nl': 'nld_Latn',
        'no': 'nob_Latn',
        'pa': 'pan_Guru',
        'pl': 'pol_Latn',
        'pt': 'por_Latn',
        'ro': 'ron_Latn',
        'ru': 'rus_Cyrl',
        'sk': 'slk_Latn',
        'sl': 'slv_Latn',
        'so': 'som_Latn',
        'sq': 'als_Latn',
        'sv': 'swe_Latn',
        'sw': 'swh_Latn',
        'ta': 'tam_Taml',
        'te': 'tel_Telu',
        'th': 'tha_Thai',
        'tl': 'tgl_Latn',
        'tr': 'tur_Latn',
        'uk': 'ukr_Cyrl',
        'ur': 'urd_Arab',
        'vi': 'vie_Latn',
        'zh-cn': 'zho_Hans',
        'zh-tw': 'zho_Hant',
    }
    
    def __init__(self):
        """Initialize the language detector"""
        self.min_text_length = 3  # Minimum characters for reliable detection
    
    def detect_language(self, text: str) -> Dict[str, any]:
        """
        Detect the language of input text
        
        Args:
            text: Input text in any language
            
        Returns:
            Dictionary containing:
            - code: ISO 639-1 language code (e.g., 'en', 'hi', 'es')
            - name: Full language name (e.g., 'English', 'Hindi')
            - nllb_code: NLLB model language code (e.g., 'eng_Latn')
            - confidence: Detection confidence (0-1)
            - probabilities: Top 3 language probabilities
        """
        try:
            # Clean text
            cleaned_text = self._clean_text(text)
            
            if len(cleaned_text) < self.min_text_length:
                return self._default_result("Text too short for detection")
            
            # Detect language with probabilities
            lang_code = detect(cleaned_text)
            probabilities = detect_langs(cleaned_text)
            
            # Get language name
            lang_name = self.LANGUAGE_NAMES.get(lang_code, lang_code.upper())
            
            # Get NLLB code
            nllb_code = self.NLLB_LANGUAGE_CODES.get(lang_code, 'eng_Latn')
            
            # Extract confidence
            confidence = 0.0
            top_probs = []
            for prob in probabilities[:3]:
                prob_dict = {
                    'code': prob.lang,
                    'name': self.LANGUAGE_NAMES.get(prob.lang, prob.lang),
                    'probability': round(prob.prob, 4)
                }
                top_probs.append(prob_dict)
                
                if prob.lang == lang_code:
                    confidence = round(prob.prob, 4)
            
            return {
                'success': True,
                'code': lang_code,
                'name': lang_name,
                'nllb_code': nllb_code,
                'confidence': confidence,
                'probabilities': top_probs,
                'is_supported': nllb_code in self.NLLB_LANGUAGE_CODES.values()
            }
            
        except Exception as e:
            return self._default_result(f"Detection failed: {str(e)}")
    
    def _clean_text(self, text: str) -> str:
        """Clean and prepare text for detection"""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Remove URLs
        text = re.sub(r'http[s]?://\S+', '', text)
        
        # Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)
        
        return text.strip()
    
    def _default_result(self, error_msg: str = "") -> Dict:
        """Return default English detection result"""
        return {
            'success': False,
            'code': 'en',
            'name': 'English',
            'nllb_code': 'eng_Latn',
            'confidence': 0.0,
            'probabilities': [],
            'is_supported': True,
            'error': error_msg
        }
    
    def is_supported(self, lang_code: str) -> bool:
        """Check if language is supported by NLLB"""
        return lang_code in self.NLLB_LANGUAGE_CODES
    
    def get_nllb_code(self, iso_code: str) -> str:
        """Convert ISO 639-1 code to NLLB code"""
        return self.NLLB_LANGUAGE_CODES.get(iso_code, 'eng_Latn')
    
    def get_language_name(self, iso_code: str) -> str:
        """Get full language name from ISO code"""
        return self.LANGUAGE_NAMES.get(iso_code, iso_code.upper())


# Quick test
if __name__ == "__main__":
    detector = LanguageDetector()
    
    test_texts = [
        "Hello, how are you today?",
        "नमस्ते, आप कैसे हैं?",
        "Bonjour, comment allez-vous?",
        "Hola, ¿cómo estás?",
        "こんにちは、お元気ですか？",
        "你好，你好吗？",
        "ᱡᱚᱦᱟᱨ",  # Santhali (may detect as Hindi/Bengali)
    ]
    
    print("=" * 70)
    print("LANGUAGE DETECTION TEST")
    print("=" * 70)
    
    for text in test_texts:
        result = detector.detect_language(text)
        print(f"\nText: {text[:50]}...")
        print(f"Detected: {result['name']} ({result['code']})")
        print(f"NLLB Code: {result['nllb_code']}")
        print(f"Confidence: {result['confidence']:.2%}")
        top_langs = [f"{p['name']} ({p['probability']:.2%})" for p in result['probabilities']]
        print(f"Top 3: {top_langs}")
