"""
Translation Service Layer
Orchestrates language detection, translation, and caching
Clean abstraction for the API layer
"""

from language_detector import LanguageDetector
from multilingual_translator import MultilingualSanthaliTranslator
from typing import Dict, Optional
import logging
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TranslationService:
    """
    High-level translation service
    
    Features:
    - Automatic language detection
    - Intelligent pivot translation
    - Performance monitoring
    - Error handling
    - Translation caching
    """
    
    def __init__(self, model_name: str = "facebook/nllb-200-distilled-600M"):
        """
        Initialize the translation service
        
        Args:
            model_name: NLLB model to use
        """
        logger.info("Initializing Translation Service...")
        
        # Initialize components
        self.language_detector = LanguageDetector()
        self.translator = None  # Lazy loaded
        self.model_name = model_name
        
        # Performance metrics
        self.metrics = {
            'total_translations': 0,
            'successful_translations': 0,
            'failed_translations': 0,
            'total_time': 0.0,
            'languages_detected': {}
        }
        
        logger.info("✓ Translation Service ready (translator will load on first use)")
    
    def _get_translator(self) -> MultilingualSanthaliTranslator:
        """Lazy load translator to speed up startup"""
        if self.translator is None:
            logger.info("Loading translator for first use...")
            self.translator = MultilingualSanthaliTranslator(self.model_name)
        return self.translator
    
    def translate(
        self,
        text: str,
        force_source_lang: Optional[str] = None,
        use_pivot: bool = True,
        return_intermediate: bool = True
    ) -> Dict[str, any]:
        """
        Main translation function with automatic language detection
        
        Args:
            text: Input text in any language
            force_source_lang: Force a specific source language (ISO code)
            use_pivot: Use English as pivot language
            return_intermediate: Include intermediate English translation
            
        Returns:
            Complete translation result with metadata
        """
        start_time = time.time()
        self.metrics['total_translations'] += 1
        
        try:
            # Step 1: Detect language (unless forced)
            if force_source_lang:
                lang_detection = {
                    'code': force_source_lang,
                    'name': self.language_detector.get_language_name(force_source_lang),
                    'nllb_code': self.language_detector.get_nllb_code(force_source_lang),
                    'confidence': 1.0,
                    'forced': True
                }
            else:
                logger.info("Detecting input language...")
                lang_detection = self.language_detector.detect_language(text)
                
                if not lang_detection.get('success', True):
                    logger.warning(f"Language detection uncertain: {lang_detection.get('error')}")
            
            # Track detected languages
            lang_code = lang_detection['code']
            self.metrics['languages_detected'][lang_code] = \
                self.metrics['languages_detected'].get(lang_code, 0) + 1
            
            logger.info(f"Detected: {lang_detection['name']} (confidence: {lang_detection['confidence']:.2%})")
            
            # Step 2: Translate to Santhali
            translator = self._get_translator()
            translation_result = translator.translate_to_santhali(
                text,
                lang_detection['nllb_code'],
                use_pivot=use_pivot
            )
            
            if not translation_result['success']:
                raise Exception(translation_result.get('error', 'Translation failed'))
            
            # Step 3: Build response
            elapsed_time = time.time() - start_time
            self.metrics['successful_translations'] += 1
            self.metrics['total_time'] += elapsed_time
            
            response = {
                'success': True,
                'input_text': text,
                'santhali_text': translation_result['translated_text'],
                'source_language': {
                    'code': lang_detection['code'],
                    'name': lang_detection['name'],
                    'nllb_code': lang_detection['nllb_code'],
                    'confidence': lang_detection['confidence'],
                    'probabilities': lang_detection.get('probabilities', [])
                },
                'translation_path': self._get_translation_path(
                    lang_detection['name'],
                    translation_result['used_pivot']
                ),
                'processing_time': round(elapsed_time, 3),
                'model': self.model_name
            }
            
            # Add intermediate English if requested and available
            if return_intermediate and translation_result.get('intermediate_english'):
                response['intermediate_english'] = translation_result['intermediate_english']
            
            logger.info(f"✓ Translation completed in {elapsed_time:.2f}s")
            return response
            
        except Exception as e:
            logger.error(f"Translation error: {str(e)}", exc_info=True)
            self.metrics['failed_translations'] += 1
            
            return {
                'success': False,
                'error': str(e),
                'input_text': text,
                'santhali_text': None,
                'processing_time': time.time() - start_time
            }
    
    def _get_translation_path(self, source_lang: str, used_pivot: bool) -> str:
        """Generate human-readable translation path"""
        if used_pivot:
            return f"{source_lang} → English → Santhali"
        else:
            return f"{source_lang} → Santhali"
    
    def batch_translate(self, texts: list) -> list:
        """
        Translate multiple texts
        
        Args:
            texts: List of input texts
            
        Returns:
            List of translation results
        """
        logger.info(f"Starting batch translation of {len(texts)} texts")
        results = []
        
        for i, text in enumerate(texts, 1):
            logger.info(f"Translating {i}/{len(texts)}")
            result = self.translate(text)
            results.append(result)
        
        return results
    
    def get_supported_languages(self) -> list:
        """
        Get list of all supported source languages
        
        Returns:
            List of language dictionaries
        """
        languages = []
        for code, name in sorted(
            self.language_detector.LANGUAGE_NAMES.items(),
            key=lambda x: x[1]
        ):
            nllb_code = self.language_detector.get_nllb_code(code)
            languages.append({
                'code': code,
                'name': name,
                'nllb_code': nllb_code,
                'supported': nllb_code in self.language_detector.NLLB_LANGUAGE_CODES.values()
            })
        
        return languages
    
    def get_metrics(self) -> Dict:
        """Get service performance metrics"""
        avg_time = (self.metrics['total_time'] / self.metrics['total_translations']
                    if self.metrics['total_translations'] > 0 else 0)
        
        return {
            'total_translations': self.metrics['total_translations'],
            'successful': self.metrics['successful_translations'],
            'failed': self.metrics['failed_translations'],
            'success_rate': (
                self.metrics['successful_translations'] / self.metrics['total_translations']
                if self.metrics['total_translations'] > 0 else 0
            ),
            'average_time': round(avg_time, 3),
            'total_time': round(self.metrics['total_time'], 2),
            'languages_detected': self.metrics['languages_detected'],
            'cache_stats': self.translator.get_cache_stats() if self.translator else None
        }
    
    def reset_metrics(self):
        """Reset performance metrics"""
        self.metrics = {
            'total_translations': 0,
            'successful_translations': 0,
            'failed_translations': 0,
            'total_time': 0.0,
            'languages_detected': {}
        }
        logger.info("Metrics reset")
    
    def clear_cache(self):
        """Clear translation cache"""
        if self.translator:
            self.translator.clear_cache()
            logger.info("Translation cache cleared")


# Quick test
if __name__ == "__main__":
    print("=" * 80)
    print("TRANSLATION SERVICE TEST")
    print("=" * 80)
    
    # Initialize service
    service = TranslationService()
    
    # Test translations
    test_inputs = [
        "Hello, how are you today?",
        "Bonjour, comment ça va?",
        "Hola, ¿cómo estás?",
        "नमस्ते, आप कैसे हैं?",
        "Olá, como você está?",
    ]
    
    for text in test_inputs:
        print(f"\n{'='*80}")
        print(f"Input: {text}")
        print("-" * 80)
        
        result = service.translate(text)
        
        if result['success']:
            print(f"✓ Success!")
            print(f"  Detected: {result['source_language']['name']} "
                  f"(confidence: {result['source_language']['confidence']:.2%})")
            print(f"  Path: {result['translation_path']}")
            if 'intermediate_english' in result:
                print(f"  English: {result['intermediate_english']}")
            print(f"  Santhali: {result['santhali_text']}")
            print(f"  Time: {result['processing_time']}s")
        else:
            print(f"✗ Failed: {result['error']}")
    
    # Show metrics
    print(f"\n{'='*80}")
    print("SERVICE METRICS")
    print("=" * 80)
    metrics = service.get_metrics()
    print(f"Total Translations: {metrics['total_translations']}")
    print(f"Success Rate: {metrics['success_rate']:.2%}")
    print(f"Average Time: {metrics['average_time']}s")
    print(f"Languages Used: {list(metrics['languages_detected'].keys())}")
    print("=" * 80)
