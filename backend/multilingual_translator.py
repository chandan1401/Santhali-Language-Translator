"""
Multilingual to Santhali Translation Engine
Implements pivot translation: Any Language → English → Santhali
Uses NLLB (No Language Left Behind) for maximum language coverage
"""

from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
import torch
from typing import Dict, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MultilingualSanthaliTranslator:
    """
    Advanced multilingual translator supporting 200+ languages → Santhali
    
    Architecture:
    - Step 1: Source Language → English (pivot language)
    - Step 2: English → Santhali
    
    Uses Meta's NLLB-200 model which supports:
    - 200+ languages
    - Low-resource languages
    - High-quality neural translation
    """
    
    def __init__(self, model_name: str = "facebook/nllb-200-distilled-600M"):
        """
        Initialize the multilingual translator
        
        Args:
            model_name: NLLB model variant
                - facebook/nllb-200-distilled-600M  (2.4GB, recommended)
                - facebook/nllb-200-distilled-1.3B  (5.2GB, better quality)
                - facebook/nllb-200-3.3B            (13GB, best quality, GPU)
        """
        logger.info(f"Loading NLLB model: {model_name}")
        logger.info("First run will download ~2.4GB model (cached for future use)")
        
        self.model_name = model_name
        self.tokenizer = AutoTokenizer.from_pretrained(
            model_name,
            src_lang="eng_Latn"  # Default source
        )
        self.model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
        
        # Move to GPU if available
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model.to(self.device)
        self.model.eval()  # Set to evaluation mode
        
        logger.info(f"✓ Model loaded successfully on {self.device.upper()}")
        
        # Language codes
        self.ENGLISH_CODE = "eng_Latn"
        self.SANTHALI_CODE = "sat_Beng"  # Santhali in Bengali script
        
        # Translation cache for repeated queries
        self._cache = {}
        self._cache_enabled = True
        self._max_cache_size = 1000
    
    def translate_to_santhali(
        self,
        text: str,
        source_lang_code: str,
        use_pivot: bool = True
    ) -> Dict[str, any]:
        """
        Main translation function: Any Language → Santhali
        
        Args:
            text: Input text in any language
            source_lang_code: NLLB language code (e.g., 'spa_Latn', 'hin_Deva')
            use_pivot: If True, uses English as pivot (recommended for quality)
            
        Returns:
            Dictionary with translation results and metadata
        """
        try:
            # Check cache
            cache_key = f"{source_lang_code}:{text}"
            if self._cache_enabled and cache_key in self._cache:
                logger.info("✓ Returning cached translation")
                return self._cache[cache_key]
            
            # If source is already English, skip pivot step
            if source_lang_code == self.ENGLISH_CODE:
                logger.info("Source is English, translating directly to Santhali")
                santhali_text = self._translate_direct(
                    text,
                    self.ENGLISH_CODE,
                    self.SANTHALI_CODE
                )
                intermediate_text = text
                
            elif not use_pivot:
                # Direct translation (not recommended, lower quality)
                logger.info(f"Direct translation: {source_lang_code} → Santhali")
                santhali_text = self._translate_direct(
                    text,
                    source_lang_code,
                    self.SANTHALI_CODE
                )
                intermediate_text = None
                
            else:
                # Pivot translation through English (recommended)
                logger.info(f"Pivot translation: {source_lang_code} → English → Santhali")
                
                # Step 1: Source → English
                english_text = self._translate_direct(
                    text,
                    source_lang_code,
                    self.ENGLISH_CODE
                )
                logger.info(f"English intermediate: {english_text[:100]}...")
                
                # Step 2: English → Santhali
                santhali_text = self._translate_direct(
                    english_text,
                    self.ENGLISH_CODE,
                    self.SANTHALI_CODE
                )
                intermediate_text = english_text
            
            result = {
                'success': True,
                'original_text': text,
                'translated_text': santhali_text,
                'source_lang_code': source_lang_code,
                'target_lang_code': self.SANTHALI_CODE,
                'intermediate_english': intermediate_text,
                'used_pivot': use_pivot and source_lang_code != self.ENGLISH_CODE,
                'model': self.model_name
            }
            
            # Cache result
            if self._cache_enabled:
                self._add_to_cache(cache_key, result)
            
            return result
            
        except Exception as e:
            logger.error(f"Translation failed: {str(e)}", exc_info=True)
            return {
                'success': False,
                'error': str(e),
                'original_text': text,
                'translated_text': None
            }
    
    def _translate_direct(
        self,
        text: str,
        source_code: str,
        target_code: str,
        max_length: int = 512
    ) -> str:
        """
        Low-level translation function for single language pair
        
        Args:
            text: Input text
            source_code: Source NLLB language code
            target_code: Target NLLB language code
            max_length: Maximum input length
            
        Returns:
            Translated text
        """
        # Set source language
        self.tokenizer.src_lang = source_code
        
        # Tokenize
        inputs = self.tokenizer(
            text,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=max_length
        )
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        # Get target language token ID
        target_lang_id = self.tokenizer.convert_tokens_to_ids(target_code)
        
        # Generate translation with optimized parameters
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                forced_bos_token_id=target_lang_id,
                max_new_tokens=256,
                num_beams=5,              # Beam search for better quality
                num_return_sequences=1,
                early_stopping=True,
                do_sample=False,          # Deterministic output
                temperature=1.0,
                repetition_penalty=1.2    # Reduce repetition
            )
        
        # Decode
        translated = self.tokenizer.batch_decode(
            outputs,
            skip_special_tokens=True
        )[0]
        
        return translated.strip()
    
    def batch_translate(
        self,
        texts: list,
        source_lang_code: str,
        use_pivot: bool = True
    ) -> list:
        """
        Batch translation for multiple texts (more efficient)
        
        Args:
            texts: List of input texts
            source_lang_code: Source language NLLB code
            use_pivot: Use English pivot
            
        Returns:
            List of translation result dictionaries
        """
        logger.info(f"Batch translating {len(texts)} texts")
        results = []
        
        for text in texts:
            result = self.translate_to_santhali(text, source_lang_code, use_pivot)
            results.append(result)
        
        return results
    
    def _add_to_cache(self, key: str, value: Dict):
        """Add translation to cache with size limit"""
        if len(self._cache) >= self._max_cache_size:
            # Remove oldest entry (simple FIFO)
            self._cache.pop(next(iter(self._cache)))
        
        self._cache[key] = value
    
    def clear_cache(self):
        """Clear translation cache"""
        self._cache.clear()
        logger.info("Translation cache cleared")
    
    def get_cache_stats(self) -> Dict:
        """Get cache statistics"""
        return {
            'size': len(self._cache),
            'max_size': self._max_cache_size,
            'enabled': self._cache_enabled
        }
    
    def english_to_santhali(self, text: str) -> str:
        """
        Convenience method: English → Santhali
        
        Args:
            text: English text
            
        Returns:
            Santhali translation
        """
        result = self.translate_to_santhali(text, self.ENGLISH_CODE, use_pivot=False)
        return result.get('translated_text', '')
    
    def santhali_to_english(self, text: str) -> str:
        """
        Convenience method: Santhali → English
        
        Args:
            text: Santhali text
            
        Returns:
            English translation
        """
        translated = self._translate_direct(
            text,
            self.SANTHALI_CODE,
            self.ENGLISH_CODE
        )
        return translated


# Quick test
if __name__ == "__main__":
    print("=" * 80)
    print("MULTILINGUAL SANTHALI TRANSLATOR TEST")
    print("=" * 80)
    
    # Initialize translator
    translator = MultilingualSanthaliTranslator()
    
    # Test cases: Different languages → Santhali
    test_cases = [
        ("Hello, how are you?", "eng_Latn", "English"),
        ("Hola, ¿cómo estás?", "spa_Latn", "Spanish"),
        ("Bonjour, comment allez-vous?", "fra_Latn", "French"),
        ("नमस्ते, आप कैसे हैं?", "hin_Deva", "Hindi"),
        ("你好吗？", "zho_Hans", "Chinese"),
    ]
    
    print("\nTranslating from multiple languages to Santhali:\n")
    
    for text, lang_code, lang_name in test_cases:
        print(f"\n{'='*80}")
        print(f"Source ({lang_name}): {text}")
        print(f"Language Code: {lang_code}")
        print("-" * 80)
        
        result = translator.translate_to_santhali(text, lang_code)
        
        if result['success']:
            print(f"✓ Translation successful!")
            if result.get('intermediate_english'):
                print(f"  Intermediate (English): {result['intermediate_english']}")
            print(f"  Santhali: {result['translated_text']}")
            print(f"  Used Pivot: {result['used_pivot']}")
        else:
            print(f"✗ Translation failed: {result.get('error')}")
    
    # Cache stats
    print(f"\n{'='*80}")
    print("Cache Statistics:")
    stats = translator.get_cache_stats()
    print(f"  Cached Translations: {stats['size']}/{stats['max_size']}")
    print(f"  Cache Enabled: {stats['enabled']}")
    print("=" * 80)
