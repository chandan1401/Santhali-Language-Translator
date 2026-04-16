"""
Santhali Translator Backend
Flask server with translation and TTS capabilities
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
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# Create audio output directory
AUDIO_DIR = Path(__file__).parent / "audio_output"
AUDIO_DIR.mkdir(exist_ok=True)


@app.route("/api/health", methods=["GET"])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "sarvam_configured": bool(SARVAM_API_KEY),
        "openai_configured": bool(OPENAI_API_KEY)
    })


@app.route("/api/translate", methods=["POST"])
def translate_text():
    """
    Translate English text to Santhali
    Uses OpenAI GPT for translation (can be swapped with other services)
    """
    try:
        data = request.json
        english_text = data.get("text", "")
        
        if not english_text:
            return jsonify({"error": "No text provided"}), 400
        
        warning = None

        # Method 1: Use OpenAI GPT for translation (with graceful fallback)
        if OPENAI_API_KEY:
            try:
                santhali_text = translate_with_openai(english_text)
            except Exception as e:
                warning = f"OpenAI unavailable; using fallback translation. ({e})"
                santhali_text = translate_fallback(english_text)
        else:
            santhali_text = translate_fallback(english_text)
        
        response = {
            "success": True,
            "original_text": english_text,
            "translated_text": santhali_text,
            "source_language": "English",
            "target_language": "Santhali"
        }
        if warning:
            response["warning"] = warning
        return jsonify(response)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


def translate_with_openai(english_text):
    """Translate using OpenAI GPT API"""
    import openai
    
    openai.api_key = OPENAI_API_KEY
    
    messages = [
        {
            "role": "system",
            "content": """You are an expert translator specializing in the Santhali language (ᱥᱟᱱᱛᱟᱲᱤ).
            Santhali is an Austroasiatic language spoken by the Santhal people in India, Bangladesh, and Nepal.
            It uses the Ol Chiki script (ᱚᱞ ᱪᱤᱠᱤ).
            
            Translate the given English text to Santhali using Ol Chiki script.
            Provide accurate, natural translations that preserve the meaning and tone.
            If certain technical terms don't have direct translations, transliterate them."""
        },
        {
            "role": "user",
            "content": f"Translate to Santhali (Ol Chiki script): {english_text}"
        }
    ]

    try:
        response = openai.chat.completions.create(
            model=OPENAI_MODEL,
            messages=messages,
            temperature=0.3
        )
    except Exception as e:
        # If the configured model isn't available on the account, retry with a safer default.
        # (OpenAI returns a 404 model_not_found for unavailable models.)
        message = str(e)
        if ("model" in message and "does not exist" in message) or ("model_not_found" in message):
            response = openai.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                temperature=0.3
            )
        else:
            raise
    
    return response.choices[0].message.content


def translate_fallback(english_text):
    """Fallback translation for testing (basic word mapping)"""
    # Basic Santhali phrases for demo
    translations = {
        "hello": "ᱡᱚᱦᱟᱨ",
        "how are you": "ᱟᱢ ᱪᱮᱫ ᱠᱟᱱᱟ",
        "thank you": "ᱥᱟᱨᱦᱟᱣ",
        "welcome": "ᱥᱟᱹᱜᱩᱱ",
        "good morning": "ᱥᱮᱛᱟᱜ ᱥᱩᱠᱩ",
        "goodbye": "ᱟᱹᱰᱤ ᱵᱟᱹᱭ",
        "yes": "ᱦᱚᱭ",
        "no": "ᱵᱟᱝ",
        "water": "ᱫᱟᱹᱠ",
        "food": "ᱡᱚᱢᱟᱜ",
        "village": "ᱟᱹᱛᱩ",
        "house": "ᱚᱲᱟᱜ",
        "tree": "ᱫᱟᱨᱮ",
        "sun": "ᱥᱤᱧ",
        "moon": "ᱧᱤᱫᱟᱹ",
        "earth": "ᱫᱷᱟᱹᱨᱛᱤ",
        "love": "ᱫᱩᱞᱟᱹᱲ",
        "peace": "ᱥᱟᱱᱛᱤ"
    }
    
    # Check for exact matches
    lower_text = english_text.lower().strip()
    if lower_text in translations:
        return translations[lower_text]
    
    # Return with note about API needed
    return f"[Translation requires API key] Original: {english_text}"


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
            return jsonify({
                "error": "Sarvam AI API key not configured",
                "message": "Please add SARVAM_API_KEY to your .env file"
            }), 503
        
        # Call Sarvam AI TTS API
        audio_data = call_sarvam_tts(text)
        
        if audio_data:
            # Save audio file
            audio_filename = f"speech_{hash(text) % 10000}.wav"
            audio_path = AUDIO_DIR / audio_filename
            
            with open(audio_path, "wb") as f:
                f.write(audio_data)
            
            return jsonify({
                "success": True,
                "audio_url": f"/api/audio/{audio_filename}",
                "text": text
            })
        else:
            return jsonify({"error": "Failed to generate speech"}), 500
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/speech-to-text", methods=["POST"])
def speech_to_text():
    """Speech-to-text is not implemented in this basic backend."""
    return jsonify({
        "success": False,
        "error": "Speech-to-text is not available in this backend. Start backend/app_enhanced.py to enable Whisper-based transcription."
    }), 501


def call_sarvam_tts(text):
    """
    Call Sarvam AI Text-to-Speech API
    Documentation: https://docs.sarvam.ai/
    """
    url = "https://api.sarvam.ai/text-to-speech"
    
    headers = {
        "Authorization": f"Bearer {SARVAM_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "text": text,
        "language_code": "sat-IN",  # Santhali language code
        "speaker": "meera",  # Default speaker (check Sarvam docs for options)
        "pitch": 0,
        "pace": 1.0,
        "loudness": 1.0,
        "speech_sample_rate": 22050,
        "enable_preprocessing": True,
        "model": "bulbul:v1"
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers)
        
        if response.status_code == 200:
            result = response.json()
            # Sarvam returns base64 encoded audio
            if "audio" in result:
                return base64.b64decode(result["audio"])
        
        print(f"Sarvam API error: {response.status_code} - {response.text}")
        return None
        
    except Exception as e:
        print(f"Sarvam API exception: {e}")
        return None


@app.route("/api/audio/<filename>", methods=["GET"])
def serve_audio(filename):
    """Serve generated audio files"""
    audio_path = AUDIO_DIR / filename
    
    if audio_path.exists():
        return send_file(audio_path, mimetype="audio/wav")
    else:
        return jsonify({"error": "Audio file not found"}), 404


@app.route("/api/process-manuscript", methods=["POST"])
def process_manuscript():
    """
    Complete pipeline: Extract text, translate, and generate speech
    """
    try:
        data = request.json
        english_text = data.get("text", "")
        
        if not english_text:
            return jsonify({"error": "No text provided"}), 400
        
        # Step 1: Translate to Santhali (with graceful fallback)
        warning = None
        if OPENAI_API_KEY:
            try:
                santhali_text = translate_with_openai(english_text)
            except Exception as e:
                warning = f"OpenAI unavailable; using fallback translation. ({e})"
                santhali_text = translate_fallback(english_text)
        else:
            santhali_text = translate_fallback(english_text)
        
        # Step 2: Generate speech (if Sarvam configured)
        audio_url = None
        if SARVAM_API_KEY:
            audio_data = call_sarvam_tts(santhali_text)
            if audio_data:
                audio_filename = f"speech_{hash(santhali_text) % 10000}.wav"
                audio_path = AUDIO_DIR / audio_filename
                with open(audio_path, "wb") as f:
                    f.write(audio_data)
                audio_url = f"/api/audio/{audio_filename}"
        
        pipeline = {
            "step1_original": english_text,
            "step2_translated": santhali_text,
            "step3_audio_url": audio_url,
            "step3_audio_status": "generated" if audio_url else "skipped (no API key)"
        }
        if warning:
            pipeline["warning"] = warning

        return jsonify({"success": True, "pipeline": pipeline})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print("=" * 50)
    print("Santhali Translator Backend")
    print("=" * 50)
    print(f"Sarvam AI configured: {bool(SARVAM_API_KEY)}")
    print(f"OpenAI configured: {bool(OPENAI_API_KEY)}")
    print("=" * 50)
    
    app.run(host="0.0.0.0", port=5002, debug=True)
