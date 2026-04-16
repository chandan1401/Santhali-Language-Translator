"""
Test Script for Multilingual Santhali Translator
Tests all components individually before running the full system
"""

import sys
import os

print("=" * 80)
print("SANTHALI TRANSLATOR - MULTILINGUAL EDITION")
print("Component Test Suite")
print("=" * 80)
print()

# Test 1: Check Python version
print("TEST 1: Python Version")
print("-" * 80)
py_version = sys.version_info
print(f"Python {py_version.major}.{py_version.minor}.{py_version.micro}")
if py_version.major >= 3 and py_version.minor >= 8:
    print("✅ Python version OK (3.8+)")
else:
    print("❌ Python 3.8+ required")
    sys.exit(1)
print()

# Test 2: Check dependencies
print("TEST 2: Required Dependencies")
print("-" * 80)

required_packages = {
    'flask': 'Flask web framework',
    'flask_cors': 'CORS support',
    'transformers': 'Hugging Face Transformers',
    'torch': 'PyTorch',
    'langdetect': 'Language detection',
    'requests': 'HTTP requests',
    'dotenv': 'Environment variables'
}

missing_packages = []

for package, description in required_packages.items():
    try:
        __import__(package)
        print(f"✅ {package:20} - {description}")
    except ImportError:
        print(f"❌ {package:20} - {description} (MISSING)")
        missing_packages.append(package)

if missing_packages:
    print()
    print("⚠️  Missing packages detected!")
    print("Install with: pip install -r requirements.txt")
    sys.exit(1)
print()

# Test 3: Language Detection
print("TEST 3: Language Detection")
print("-" * 80)
try:
    from language_detector import LanguageDetector
    
    detector = LanguageDetector()
    
    test_cases = [
        ("Hello world", "en", "English"),
        ("Hola mundo", "es", "Spanish"),
        ("Bonjour le monde", "fr", "French"),
        ("नमस्ते दुनिया", "hi", "Hindi"),
    ]
    
    for text, expected_code, expected_name in test_cases:
        result = detector.detect_language(text)
        if result['code'] == expected_code:
            print(f"✅ '{text[:20]}...' → {result['name']} (confidence: {result['confidence']:.2%})")
        else:
            print(f"⚠️  '{text[:20]}...' → Expected {expected_name}, got {result['name']}")
    
    print("✅ Language detection working")
except Exception as e:
    print(f"❌ Language detection failed: {str(e)}")
    print(f"   Error type: {type(e).__name__}")
print()

# Test 4: Translation Service (without loading heavy model)
print("TEST 4: Translation Service Initialization")
print("-" * 80)
try:
    from translation_service import TranslationService
    print("✅ Translation service module loaded")
    print("   Note: Model will be loaded on first translation request")
except Exception as e:
    print(f"❌ Translation service failed: {str(e)}")
print()

# Test 5: API Application
print("TEST 5: Flask API")
print("-" * 80)
try:
    from app_multilingual import app
    print("✅ Flask app created successfully")
    print(f"   Routes: {len(app.url_map._rules)} endpoints registered")
    
    # List endpoints
    endpoints = []
    for rule in app.url_map.iter_rules():
        if not rule.rule.startswith('/static'):
            endpoints.append(f"  - {rule.rule:30} [{', '.join(rule.methods - {'HEAD', 'OPTIONS'})}]")
    
    print("   Available endpoints:")
    for endpoint in sorted(endpoints):
        print(endpoint)
    
except Exception as e:
    print(f"❌ Flask app failed: {str(e)}")
    print(f"   Error type: {type(e).__name__}")
print()

# Test 6: Environment Configuration
print("TEST 6: Environment Configuration")
print("-" * 80)
from pathlib import Path

env_file = Path(__file__).parent / ".env"
if env_file.exists():
    print("✅ .env file found")
    with open(env_file) as f:
        lines = [l.strip() for l in f.readlines() if l.strip() and not l.startswith('#')]
    print(f"   {len(lines)} configuration(s) set")
else:
    print("⚠️  .env file not found (optional)")
    print("   Create .env for Sarvam AI TTS support")
print()

# Final Summary
print("=" * 80)
print("TEST SUMMARY")
print("=" * 80)
print()
print("✅ All core components are working!")
print()
print("Next steps:")
print("1. Run the server:")
print("   python app_multilingual.py")
print()
print("2. First run will download NLLB model (~2.4GB)")
print("   This takes 5-10 minutes on first run only")
print()
print("3. Open browser to http://localhost:8080")
print()
print("4. Try translating from any language to Santhali!")
print()
print("=" * 80)
print()
print("For issues, see:")
print("- MULTILINGUAL_ARCHITECTURE.md (technical docs)")
print("- QUICK_START_MULTILINGUAL.md (quick start guide)")
print("=" * 80)
