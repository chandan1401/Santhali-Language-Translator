"""
Santhali Translator Backend - Local Open Source Version
Uses NLLB model instead of OpenAI
"""

import os
import base64
import requests
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from dotenv import load_dotenv
import json
from pathlib import Path

load_dotenv()

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Configuration
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY", "")
USE_LOCAL_MODEL = True  # Set to True to use local NLLB model

# Create audio output directory
AUDIO_DIR = Path(__file__).parent / "audio_output"
AUDIO_DIR.mkdir(exist_ok=True)

# Global translator instance (lazy loaded)
_translator = None

def get_translator():
    """Lazy load the translator to avoid slow startup"""
    global _translator
    if _translator is None:
        print("Loading local translation model...")
        from local_translator import SanthaliTranslator
        _translator = SanthaliTranslator()
    return _translator


@app.route("/api/health", methods=["GET"])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "translation_mode": "local_nllb" if USE_LOCAL_MODEL else "openai",
        "sarvam_configured": bool(SARVAM_API_KEY)
    })


@app.route("/api/translate", methods=["POST"])
def translate_text():
    """
    Translate English text to Santhali using local NLLB model
    """
    try:
        data = request.json
        english_text = data.get("text", "")
        
        if not english_text:
            return jsonify({"error": "No text provided"}), 400
        
        if USE_LOCAL_MODEL:
            translator = get_translator()
            santhali_text = translator.english_to_santhali(english_text)
        else:
            santhali_text = translate_fallback(english_text)
        
        return jsonify({
            "success": True,
            "original_text": english_text,
            "translated_text": santhali_text,
            "source_language": "English",
            "target_language": "Santhali",
            "model": "NLLB-200" if USE_LOCAL_MODEL else "fallback"
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/translate-reverse", methods=["POST"])
def translate_reverse():
    """
    Translate Santhali text to English
    """
    try:
        data = request.json
        santhali_text = data.get("text", "")
        
        if not santhali_text:
            return jsonify({"error": "No text provided"}), 400
        
        if USE_LOCAL_MODEL:
            translator = get_translator()
            english_text = translator.santhali_to_english(santhali_text)
        else:
            english_text = "[Reverse translation requires local model]"
        
        return jsonify({
            "success": True,
            "original_text": santhali_text,
            "translated_text": english_text,
            "source_language": "Santhali",
            "target_language": "English",
            "model": "NLLB-200" if USE_LOCAL_MODEL else "fallback"
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


def translate_fallback(text):
    """Fallback translation for testing"""
    # Basic word mappings for demo
    fallback_dict = {
        "hello": "ᱡᱚᱦᱟᱨ",
        "welcome": "ᱥᱟᱹᱜᱩᱱ",
        "thank you": "ᱵᱟᱝ ᱵᱟᱰᱟᱭ",
        "water": "ᱫᱟᱜ",
        "food": "ᱡᱚᱢᱟᱜ",
        "yes": "ᱦᱚᱭ",
        "no": "ᱵᱟᱝ"
    }
    
    result = text.lower()
    for eng, san in fallback_dict.items():
        result = result.replace(eng, san)
    
    return result if result != text.lower() else f"[Translation pending: {text}]"


@app.route("/api/text-to-speech", methods=["POST"])
def text_to_speech():
    """
    Convert Santhali text to speech using Sarvam AI
    """
    try:
        data = request.json
        text = data.get("text", "")
        
        if not text:
            return jsonify({"error": "No text provided"}), 400
        
        if not SARVAM_API_KEY:
            return jsonify({"error": "Sarvam API key not configured"}), 400
        
        # Call Sarvam AI TTS API
        audio_data = call_sarvam_tts(text)
        
        if audio_data:
            # Save audio file
            filename = f"speech_{hash(text) % 10000}.wav"
            filepath = AUDIO_DIR / filename
            
            with open(filepath, "wb") as f:
                f.write(base64.b64decode(audio_data))
            
            return jsonify({
                "success": True,
                "audio_url": f"/api/audio/{filename}",
                "text": text
            })
        else:
            return jsonify({"error": "TTS generation failed"}), 500
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500


def call_sarvam_tts(text):
    """Call Sarvam AI Text-to-Speech API"""
    url = "https://api.sarvam.ai/text-to-speech"
    
    headers = {
        "Content-Type": "application/json",
        "API-Subscription-Key": SARVAM_API_KEY
    }
    
    payload = {
        "inputs": [text],
        "target_language_code": "hi-IN",  # Using Hindi as Santhali not directly available
        "speaker": "meera",
        "model": "bulbul:v1"
    }
    
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        return data.get("audios", [None])[0]
    return None


@app.route("/api/audio/<filename>", methods=["GET"])
def serve_audio(filename):
    """Serve generated audio files"""
    filepath = AUDIO_DIR / filename
    if filepath.exists():
        return send_file(filepath, mimetype="audio/wav")
    return jsonify({"error": "Audio file not found"}), 404


@app.route("/api/process-manuscript", methods=["POST"])
def process_manuscript():
    """
    Complete pipeline: Translate English to Santhali and generate speech
    """
    try:
        data = request.json
        english_text = data.get("text", "")
        
        if not english_text:
            return jsonify({"error": "No text provided"}), 400
        
        # Step 1: Translate
        if USE_LOCAL_MODEL:
            translator = get_translator()
            santhali_text = translator.english_to_santhali(english_text)
        else:
            santhali_text = translate_fallback(english_text)
        
        result = {
            "success": True,
            "original_text": english_text,
            "translated_text": santhali_text,
            "model": "NLLB-200" if USE_LOCAL_MODEL else "fallback"
        }
        
        # Step 2: Generate speech (if Sarvam configured)
        if SARVAM_API_KEY:
            audio_data = call_sarvam_tts(santhali_text)
            if audio_data:
                filename = f"manuscript_{hash(english_text) % 10000}.wav"
                filepath = AUDIO_DIR / filename
                with open(filepath, "wb") as f:
                    f.write(base64.b64decode(audio_data))
                result["audio_url"] = f"/api/audio/{filename}"
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/model-info", methods=["GET"])
def model_info():
    """Get information about the translation model"""
    return jsonify({
        "model_name": "NLLB-200 (No Language Left Behind)",
        "provider": "Meta AI",
        "license": "CC-BY-NC 4.0",
        "supported_languages": ["English", "Santhali", "Hindi", "Bengali"],
        "santhali_code": "sat_Olck",
        "script": "Ol Chiki (ᱚᱞ ᱪᱤᱠᱤ)",
        "is_open_source": True,
        "runs_locally": True
    })


if __name__ == "__main__":
    print("=" * 50)
    print("Santhali Translator - Open Source Local Model")
    print("=" * 50)
    print("Model: Meta NLLB-200 (600M)")
    print("Port: 5002")
    print("=" * 50)
    print("NOTE: Model will load on first translation request.")
    print("First translation may take 30-60 seconds.")
    print("=" * 50)
    
    # Don't pre-load - let it load on first request to avoid memory issues
    # get_translator()
    
    app.run(host="0.0.0.0", port=5002, debug=False, threaded=False)
