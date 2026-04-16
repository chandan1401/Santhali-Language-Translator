"""
Local Open-Source Santhali Translator
Uses Meta's NLLB (No Language Left Behind) model
Santhali language code: sat_Beng (Santhali in Bengali script)
Note: Ol Chiki script (sat_Olck) is only in full 3.3B model with GPU
"""

from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
import torch

class SanthaliTranslator:
    def __init__(self, model_name="facebook/nllb-200-distilled-600M"):
        """
        Initialize the translator with NLLB model
        
        Model options (choose based on your hardware):
        - "facebook/nllb-200-distilled-600M"  (~2.4GB, faster, good quality) ← USING THIS
        - "facebook/nllb-200-distilled-1.3B"  (~5.2GB, better quality, needs 8GB+ RAM)
        - "facebook/nllb-200-3.3B"            (~13GB, best quality, needs GPU)
        
        Note: Using 600M for best compatibility with most systems.
        """
        print(f"Loading model: {model_name}")
        print("This may take a few minutes on first run (downloading model)...")
        
        self.model_name = model_name
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
        
        # Move to GPU if available
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model.to(self.device)
        self.model.eval()
        print(f"Model loaded on: {self.device}")
        
        # Language codes for NLLB
        # Note: Distilled models use sat_Beng, full model has sat_Olck
        self.lang_codes = {
            "english": "eng_Latn",
            "santhali": "sat_Beng",  # Santhali in Bengali script (distilled models)
            "hindi": "hin_Deva",
            "bengali": "ben_Beng",
            "sanskrit": "san_Deva"
        }
    
    def translate(self, text, source_lang="english", target_lang="santhali"):
        """
        Translate text between languages
        
        Args:
            text: Input text to translate
            source_lang: Source language (english, santhali, hindi, bengali)
            target_lang: Target language (english, santhali, hindi, bengali)
        
        Returns:
            Translated text
        """
        src_code = self.lang_codes.get(source_lang, source_lang)
        tgt_code = self.lang_codes.get(target_lang, target_lang)
        
        # Set source language for tokenizer
        self.tokenizer.src_lang = src_code
        
        # Tokenize input
        inputs = self.tokenizer(text, return_tensors="pt", padding=True, truncation=True, max_length=512)
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        # Get target language token ID
        target_lang_id = self.tokenizer.convert_tokens_to_ids(tgt_code)
        
        # Generate translation
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                forced_bos_token_id=target_lang_id,
                max_new_tokens=256,
                num_beams=5,
                num_return_sequences=1,
                early_stopping=True,
                do_sample=False
            )
        
        # Decode output
        translated = self.tokenizer.batch_decode(outputs, skip_special_tokens=True)[0]
        return translated
    
    def english_to_santhali(self, text):
        """Shortcut for English to Santhali translation"""
        return self.translate(text, "english", "santhali")
    
    def santhali_to_english(self, text):
        """Shortcut for Santhali to English translation"""
        return self.translate(text, "santhali", "english")


# Quick test
if __name__ == "__main__":
    print("=" * 50)
    print("Santhali Translator - Local Model Test")
    print("=" * 50)
    
    translator = SanthaliTranslator()
    
    # Test translations
    test_sentences = [
        "Hello, how are you?",
        "My name is John.",
        "Welcome to our village.",
        "The sun is rising.",
        "I love my family."
    ]
    
    print("\n--- English to Santhali ---")
    for sentence in test_sentences:
        result = translator.english_to_santhali(sentence)
        print(f"EN: {sentence}")
        print(f"ST: {result}")
        print()
