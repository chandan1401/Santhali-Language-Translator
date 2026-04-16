"""
Quick test script for the local Santhali translator
Run this to verify the model works before starting the server
"""

print("=" * 60)
print("Testing Local Santhali Translation Model")
print("=" * 60)
print()

# Check if dependencies are installed
try:
    import torch
    print(f"✓ PyTorch installed (version {torch.__version__})")
    print(f"  CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"  GPU: {torch.cuda.get_device_name(0)}")
except ImportError:
    print("✗ PyTorch not installed. Run: pip install torch")
    exit(1)

try:
    import transformers
    print(f"✓ Transformers installed (version {transformers.__version__})")
except ImportError:
    print("✗ Transformers not installed. Run: pip install transformers")
    exit(1)

try:
    import sentencepiece
    print("✓ SentencePiece installed")
except ImportError:
    print("✗ SentencePiece not installed. Run: pip install sentencepiece")
    exit(1)

print()
print("Loading NLLB model (first time will download ~2.4GB)...")
print("This may take a few minutes...")
print()

from local_translator import SanthaliTranslator

# Initialize translator
translator = SanthaliTranslator()

# Test sentences
print()
print("=" * 60)
print("Translation Tests")
print("=" * 60)

test_sentences = [
    "Hello",
    "How are you?",
    "My name is a student.",
    "Welcome to our village.",
    "I love my family.",
    "The water is clean.",
    "Good morning",
    "Thank you very much."
]

print("\n--- English → Santhali ---\n")
for sentence in test_sentences:
    result = translator.english_to_santhali(sentence)
    print(f"EN: {sentence}")
    print(f"ᱥᱟ: {result}")
    print()

print("=" * 60)
print("Test complete! Your local translator is working.")
print("Run 'python app_local.py' to start the server.")
print("=" * 60)
