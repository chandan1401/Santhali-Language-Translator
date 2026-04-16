"""
Test Script for Ol-Chiki Santhali Model Integration
This script tests the anandohm/01-chiki_Santhali model
"""

import sys

print("=" * 70)
print(" Testing Ol-Chiki Santhali Model")
print("=" * 70)
print()

# Check if transformers is installed
try:
    import transformers
    print(f"✓ Transformers version: {transformers.__version__}")
except ImportError:
    print("❌ Transformers not installed")
    print("Install with: pip install transformers torch")
    sys.exit(1)

# Check if torch is installed
try:
    import torch
    print(f"✓ PyTorch version: {torch.__version__}")
    print(f"✓ CUDA available: {torch.cuda.is_available()}")
except ImportError:
    print("❌ PyTorch not installed")
    print("Install with: pip install torch")
    sys.exit(1)

print()
print("-" * 70)
print(" Loading Ol-Chiki Santhali Translator...")
print("-" * 70)

try:
    from olchiki_translator import OlChikiSanthaliTranslator
    
    # Initialize translator
    translator = OlChikiSanthaliTranslator()
    
    # Print model info
    print()
    info = translator.get_model_info()
    print("Model Information:")
    for key, value in info.items():
        print(f"  • {key}: {value}")
    
    print()
    print("=" * 70)
    print(" Translation Tests")
    print("=" * 70)
    
    # Test sentences
    test_cases = [
        "Hello, how are you?",
        "Welcome to our village",
        "Thank you very much",
        "What is your name?",
        "Good morning",
        "I love Santhali language"
    ]
    
    for i, text in enumerate(test_cases, 1):
        print(f"\n{i}. English: {text}")
        result = translator.english_to_santhali(text)
        print(f"   Santhali: {result['santhali']}")
        print(f"   Romanized: {result['romanized']}")
        print(f"   Script: {result['script']}")
    
    print()
    print("=" * 70)
    print(" ✓ All tests completed successfully!")
    print("=" * 70)
    print()
    print("The Ol-Chiki model is ready to use in your translator!")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    print()
    import traceback
    traceback.print_exc()
    print()
    print("Troubleshooting:")
    print("1. Make sure olchiki_translator.py is in the backend folder")
    print("2. Install required packages: pip install transformers torch")
    print("3. Check internet connection (first run downloads model)")
