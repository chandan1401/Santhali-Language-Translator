"""
Ol-Chiki Santhali Translator
Uses the specialized anandohm/01-chiki_Santhali model from Hugging Face
This model is specifically trained for Santhali (ᱥᱟᱱᱛᱟᱲᱤ) in Ol-Chiki script
"""

from transformers import AutoModelForSeq2SeqLM, AutoTokenizer, pipeline
import torch
from typing import Optional

class OlChikiSanthaliTranslator:
    """
    Translator using the specialized Ol-Chiki Santhali model
    Model: anandohm/01-chiki_Santhali
    """
    
    def __init__(self, model_name="anandohm/01-chiki_Santhali"):
        """
        Initialize the Ol-Chiki Santhali translator
        
        Args:
            model_name: Hugging Face model identifier
        """
        print(f"Loading Ol-Chiki Santhali model: {model_name}")
        print("This is a specialized model for Santhali language...")
        
        try:
            self.model_name = model_name
            self.tokenizer = AutoTokenizer.from_pretrained(
                model_name,
                trust_remote_code=True
            )
            self.model = AutoModelForSeq2SeqLM.from_pretrained(
                model_name,
                trust_remote_code=True
            )
            
            # Move to GPU if available
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            self.model.to(self.device)
            self.model.eval()
            
            print(f"✓ Model loaded successfully on: {self.device}")
            print(f"✓ Vocabulary size: {len(self.tokenizer)}")
            
        except Exception as e:
            print(f"Error loading model: {e}")
            raise
    
    def translate(self, text: str, source_lang: str = "en", target_lang: str = "sat") -> str:
        """
        Translate text to/from Santhali
        
        Args:
            text: Input text to translate
            source_lang: Source language code (en, hi, bn, sat)
            target_lang: Target language code (en, hi, bn, sat)
        
        Returns:
            Translated text in Ol-Chiki script for Santhali
        """
        try:
            # Prepare input with language markers if model supports it
            # Format: "translate {source_lang} to {target_lang}: {text}"
            input_text = f"translate {source_lang} to {target_lang}: {text}"
            
            # Tokenize
            inputs = self.tokenizer(
                input_text,
                return_tensors="pt",
                padding=True,
                truncation=True,
                max_length=512
            )
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Generate translation
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=256,
                    num_beams=5,
                    num_return_sequences=1,
                    early_stopping=True,
                    do_sample=False,
                    temperature=1.0
                )
            
            # Decode output
            translated = self.tokenizer.batch_decode(
                outputs,
                skip_special_tokens=True
            )[0]
            
            return translated.strip()
            
        except Exception as e:
            print(f"Translation error: {e}")
            return f"Translation failed: {str(e)}"
    
    def english_to_santhali(self, text: str) -> dict:
        """
        Translate English to Santhali (Ol-Chiki script)
        
        Args:
            text: English text to translate
        
        Returns:
            Dictionary with translated text and metadata
        """
        santhali_text = self.translate(text, source_lang="en", target_lang="sat")
        
        # Generate romanization for pronunciation
        romanized = self._romanize_santhali(santhali_text)
        
        return {
            "santhali": santhali_text,
            "romanized": romanized,
            "script": "Ol-Chiki",
            "model": self.model_name
        }
    
    def santhali_to_english(self, text: str) -> str:
        """
        Translate Santhali (Ol-Chiki) to English
        
        Args:
            text: Santhali text in Ol-Chiki script
        
        Returns:
            English translation
        """
        return self.translate(text, source_lang="sat", target_lang="en")
    
    def hindi_to_santhali(self, text: str) -> dict:
        """
        Translate Hindi to Santhali (Ol-Chiki script)
        
        Args:
            text: Hindi text to translate
        
        Returns:
            Dictionary with translated text and metadata
        """
        santhali_text = self.translate(text, source_lang="hi", target_lang="sat")
        romanized = self._romanize_santhali(santhali_text)
        
        return {
            "santhali": santhali_text,
            "romanized": romanized,
            "script": "Ol-Chiki",
            "model": self.model_name
        }
    
    def _romanize_santhali(self, santhali_text: str) -> str:
        """
        Convert Ol-Chiki script to Latin/Roman script for pronunciation
        Basic Ol-Chiki to Roman transliteration
        
        Args:
            santhali_text: Text in Ol-Chiki script
        
        Returns:
            Romanized text
        """
        # Basic Ol-Chiki to Roman mapping
        ol_chiki_map = {
            'ᱚ': 'o', 'ᱛ': 't', 'ᱜ': 'g', 'ᱝ': 'ng', 'ᱞ': 'l',
            'ᱟ': 'a', 'ᱠ': 'k', 'ᱡ': 'j', 'ᱢ': 'm', 'ᱣ': 'w',
            'ᱤ': 'i', 'ᱥ': 's', 'ᱦ': 'h', 'ᱧ': 'ñ', 'ᱨ': 'r',
            'ᱩ': 'u', 'ᱪ': 'c', 'ᱫ': 'd', 'ᱬ': 'n', 'ᱭ': 'y',
            'ᱮ': 'e', 'ᱯ': 'p', 'ᱰ': 'ḍ', 'ᱱ': 'n', 'ᱲ': 'ṛ',
            'ᱳ': 'o', 'ᱴ': 'ṭ', 'ᱵ': 'b', 'ᱶ': 'ã', 'ᱷ': 'ḥ',
            'ᱸ': 'ã', 'ᱹ': '', 'ᱺ': 'ḥ', 'ᱻ': '', 'ᱼ': '',
            'ᱽ': ''
        }
        
        romanized = ""
        for char in santhali_text:
            romanized += ol_chiki_map.get(char, char)
        
        return romanized.strip()
    
    def detect_language(self, text: str) -> str:
        """
        Detect if text is in Santhali (Ol-Chiki) or other language
        
        Args:
            text: Input text
        
        Returns:
            Language code: 'sat' for Santhali, 'other' for non-Santhali
        """
        # Check if text contains Ol-Chiki Unicode characters (U+1C50 to U+1C7F)
        ol_chiki_range = range(0x1C50, 0x1C80)
        
        for char in text:
            if ord(char) in ol_chiki_range:
                return "sat"
        
        return "other"
    
    def get_model_info(self) -> dict:
        """
        Get information about the loaded model
        
        Returns:
            Dictionary with model information
        """
        return {
            "model_name": self.model_name,
            "device": self.device,
            "vocab_size": len(self.tokenizer),
            "script": "Ol-Chiki (ᱚᱞ ᱪᱤᱠᱤ)",
            "language": "Santhali (ᱥᱟᱱᱛᱟᱲᱤ)",
            "author": "anandohm",
            "source": "HuggingFace"
        }


# Test function
def test_translator():
    """Test the Ol-Chiki translator"""
    print("=" * 60)
    print("Testing Ol-Chiki Santhali Translator")
    print("=" * 60)
    
    try:
        translator = OlChikiSanthaliTranslator()
        
        # Print model info
        info = translator.get_model_info()
        print("\nModel Information:")
        for key, value in info.items():
            print(f"  {key}: {value}")
        
        # Test English to Santhali
        print("\n" + "-" * 60)
        test_sentences = [
            "Hello, how are you?",
            "Welcome to our village",
            "Thank you very much",
            "What is your name?"
        ]
        
        for sentence in test_sentences:
            print(f"\nEnglish: {sentence}")
            result = translator.english_to_santhali(sentence)
            print(f"Santhali: {result['santhali']}")
            print(f"Romanized: {result['romanized']}")
        
        print("\n" + "=" * 60)
        print("Test completed!")
        
    except Exception as e:
        print(f"Error during testing: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_translator()
