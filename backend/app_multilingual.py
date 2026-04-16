"""
Santhali Translator Backend - Multilingual Edition
Flask API with support for ANY language → Santhali translation

Features:
- Automatic language detection (200+ languages)
- Pivot translation through English for better quality
- Translation caching for performance
- Comprehensive error handling
- Performance metrics
- Text-to-Speech support (Sarvam AI)

Architecture:
  Input (Any Language) → Detect Language → Translate → Santhali → TTS → Audio
"""

import os
import base64
import requests
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from dotenv import load_dotenv
import json
from pathlib import Path
from translation_service import TranslationService
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

load_dotenv()

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Configuration
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")  # Optional fallback
MODEL_NAME = os.getenv("NLLB_MODEL", "facebook/nllb-200-distilled-600M")

# Create audio output directory
AUDIO_DIR = Path(__file__).parent / "audio_output"
AUDIO_DIR.mkdir(exist_ok=True)

# Global translation service (lazy loaded)
_translation_service = None


def get_translation_service() -> TranslationService:
    """Lazy load translation service"""
    global _translation_service
    if _translation_service is None:
        logger.info("Initializing Translation Service...")
        _translation_service = TranslationService(model_name=MODEL_NAME)
    return _translation_service


@app.route("/api/health", methods=["GET"])
def health_check():
    """
    Health check endpoint
    Returns API status and configuration
    """
    service = get_translation_service()
    metrics = service.get_metrics()
    
    return jsonify({
        "status": "healthy",
        "version": "2.0.0-multilingual",
        "features": {
            "multilingual_translation": True,
            "auto_language_detection": True,
            "text_to_speech": bool(SARVAM_API_KEY),
            "translation_cache": True
        },
        "model": MODEL_NAME,
        "supported_languages": 200,
        "metrics": {
            "total_translations": metrics['total_translations'],
            "success_rate": f"{metrics['success_rate']:.1%}",
            "avg_processing_time": f"{metrics['average_time']}s"
        }
    })


@app.route("/api/detect-language", methods=["POST"])
def detect_language():
    """
    Detect the language of input text
    
    Request:
        {
            "text": "Hello world"
        }
    
    Response:
        {
            "success": true,
            "language": {
                "code": "en",
                "name": "English",
                "confidence": 0.9999
            }
        }
    """
    try:
        data = request.json
        text = data.get("text", "")
        
        if not text:
            return jsonify({"error": "No text provided"}), 400
        
        service = get_translation_service()
        detection_result = service.language_detector.detect_language(text)
        
        return jsonify({
            "success": True,
            "language": {
                "code": detection_result['code'],
                "name": detection_result['name'],
                "nllb_code": detection_result['nllb_code'],
                "confidence": detection_result['confidence']
            },
            "top_probabilities": detection_result.get('probabilities', [])
        })
        
    except Exception as e:
        logger.error(f"Language detection failed: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route("/api/translate", methods=["POST"])
def translate_text():
    """
    Translate from ANY language to Santhali
    
    Request:
        {
            "text": "Hello, how are you?",
            "source_language": "en" (optional, auto-detected if not provided),
            "use_pivot": true (optional, default: true),
            "return_intermediate": true (optional, default: true)
        }
    
    Response:
        {
            "success": true,
            "input_text": "Hello, how are you?",
            "santhali_text": "ᱟᱢ ᱪᱮᱫ ᱞᱮᱠᱟ ᱢᱮᱱᱟᱢᱟ?",
            "source_language": {
                "code": "en",
                "name": "English",
                "confidence": 0.9999
            },
            "intermediate_english": "Hello, how are you?",
            "translation_path": "English → Santhali",
            "processing_time": 1.234,
            "model": "facebook/nllb-200-distilled-600M"
        }
    """
    try:
        data = request.json
        text = data.get("text", "")
        source_lang = data.get("source_language")  # Optional
        use_pivot = data.get("use_pivot", True)
        return_intermediate = data.get("return_intermediate", True)
        
        if not text:
            return jsonify({"error": "No text provided"}), 400
        
        # Translate using the service
        service = get_translation_service()
        result = service.translate(
            text,
            force_source_lang=source_lang,
            use_pivot=use_pivot,
            return_intermediate=return_intermediate
        )
        
        if not result['success']:
            return jsonify(result), 500
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Translation failed: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route("/api/text-to-speech", methods=["POST"])
def text_to_speech():
    """
    Convert Santhali text to speech using Sarvam AI
    
    Request:
        {
            "text": "ᱡᱚᱦᱟᱨ",
            "language": "san"
        }
    
    Response:
        {
            "success": true,
            "audio_url": "/api/audio/santhali_20240203_123456.wav",
            "text": "ᱡᱚᱦᱟᱨ"
        }
    """
    try:
        if not SARVAM_API_KEY:
            return jsonify({
                "error": "Sarvam AI API key not configured",
                "success": False
            }), 503
        
        data = request.json
        santhali_text = data.get("text", "")
        target_language = data.get("language", "san")  # Sanskrit closest to Santhali
        
        if not santhali_text:
            return jsonify({"error": "No text provided"}), 400
        
        # Call Sarvam AI TTS API
        tts_result = generate_sarvam_tts(santhali_text, target_language)
        
        if tts_result["success"]:
            return jsonify(tts_result)
        else:
            return jsonify(tts_result), 500
            
    except Exception as e:
        logger.error(f"TTS failed: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route("/api/process-full", methods=["POST"])
def process_full_pipeline():
    """
    Complete pipeline: Detect Language → Translate → Generate Speech
    
    Request:
        {
            "text": "Hello, how are you?"
        }
    
    Response:
        {
            "success": true,
            "input_text": "Hello, how are you?",
            "detected_language": "English",
            "santhali_text": "ᱟᱢ ᱪᱮᱫ ᱞᱮᱠᱟ ᱢᱮᱱᱟᱢᱟ?",
            "audio_url": "/api/audio/santhali_20240203_123456.wav",
            "processing_time": 2.5
        }
    """
    try:
        data = request.json
        text = data.get("text", "")
        
        if not text:
            return jsonify({"error": "No text provided"}), 400
        
        # Step 1: Translate
        service = get_translation_service()
        translation_result = service.translate(text)
        
        if not translation_result['success']:
            return jsonify(translation_result), 500
        
        # Step 2: Generate speech (if Sarvam API available)
        audio_url = None
        if SARVAM_API_KEY:
            tts_result = generate_sarvam_tts(
                translation_result['santhali_text'],
                "san"  # Sanskrit
            )
            if tts_result["success"]:
                audio_url = tts_result["audio_url"]
        
        # Build response
        response = {
            "success": True,
            "input_text": text,
            "detected_language": translation_result['source_language']['name'],
            "language_confidence": translation_result['source_language']['confidence'],
            "santhali_text": translation_result['santhali_text'],
            "translation_path": translation_result['translation_path'],
            "audio_url": audio_url,
            "processing_time": translation_result['processing_time']
        }
        
        if 'intermediate_english' in translation_result:
            response['intermediate_english'] = translation_result['intermediate_english']
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Full pipeline failed: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route("/api/supported-languages", methods=["GET"])
def get_supported_languages():
    """
    Get list of all supported source languages
    
    Response:
        {
            "total": 200,
            "languages": [
                {"code": "en", "name": "English", "supported": true},
                {"code": "es", "name": "Spanish", "supported": true},
                ...
            ]
        }
    """
    try:
        service = get_translation_service()
        languages = service.get_supported_languages()
        
        return jsonify({
            "total": len(languages),
            "languages": languages
        })
        
    except Exception as e:
        logger.error(f"Failed to get languages: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route("/api/metrics", methods=["GET"])
def get_metrics():
    """
    Get service performance metrics
    
    Response:
        {
            "total_translations": 42,
            "success_rate": 0.95,
            "average_time": 1.234,
            "languages_detected": {"en": 20, "es": 10, ...}
        }
    """
    try:
        service = get_translation_service()
        metrics = service.get_metrics()
        return jsonify(metrics)
        
    except Exception as e:
        logger.error(f"Failed to get metrics: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


@app.route("/api/clear-cache", methods=["POST"])
def clear_cache():
    """Clear translation cache"""
    try:
        service = get_translation_service()
        service.clear_cache()
        return jsonify({"success": True, "message": "Cache cleared"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/audio/<filename>", methods=["GET"])
def serve_audio(filename):
    """Serve audio files"""
    try:
        audio_path = AUDIO_DIR / filename
        if audio_path.exists():
            return send_file(audio_path, mimetype="audio/wav")
        else:
            return jsonify({"error": "Audio file not found"}), 404
    except Exception as e:
        logger.error(f"Audio serve failed: {str(e)}", exc_info=True)
        return jsonify({"error": str(e)}), 500


def generate_sarvam_tts(text: str, language: str = "san") -> dict:
    """
    Generate speech using Sarvam AI TTS API
    
    Args:
        text: Text to convert to speech
        language: Language code (san for Sanskrit, closest to Santhali)
    
    Returns:
        Dictionary with success status and audio URL
    """
    try:
        import time
        
        # Sarvam AI TTS endpoint
        url = "https://api.sarvam.ai/text-to-speech"
        
        headers = {
            "API-Subscription-Key": SARVAM_API_KEY,
            "Content-Type": "application/json"
        }
        
        payload = {
            "inputs": [text],
            "target_language_code": language,
            "speaker": "meera",
            "pitch": 0,
            "pace": 1.0,
            "loudness": 1.5,
            "speech_sample_rate": 8000,
            "enable_preprocessing": True,
            "model": "bulbul:v1"
        }
        
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        
        result = response.json()
        
        # Save audio file
        if "audios" in result and len(result["audios"]) > 0:
            audio_base64 = result["audios"][0]
            audio_bytes = base64.b64decode(audio_base64)
            
            timestamp = int(time.time())
            filename = f"santhali_{timestamp}.wav"
            audio_path = AUDIO_DIR / filename
            
            with open(audio_path, "wb") as f:
                f.write(audio_bytes)
            
            return {
                "success": True,
                "audio_url": f"/api/audio/{filename}",
                "text": text
            }
        else:
            return {
                "success": False,
                "error": "No audio generated"
            }
            
    except Exception as e:
        logger.error(f"Sarvam TTS failed: {str(e)}", exc_info=True)
        return {
            "success": False,
            "error": str(e)
        }


if __name__ == "__main__":
    print("=" * 80)
    print("SANTHALI TRANSLATOR - MULTILINGUAL EDITION")
    print("=" * 80)
    print("Model:", MODEL_NAME)
    print("Sarvam AI TTS:", "Configured" if SARVAM_API_KEY else "Not configured")
    print("Supported Languages: 200+")
    print("=" * 80)
    print()
    
    # Run Flask app
    app.run(
        host="0.0.0.0",
        port=5002,
        debug=True
    )
