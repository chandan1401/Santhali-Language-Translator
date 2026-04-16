"""
Enhanced Santhali Translator Backend
Supports multiple translation models:
1. OpenAI GPT-4 (API-based)
2. NLLB-200 (Meta's open-source model)
3. Ol-Chiki Santhali (Specialized model by anandohm)
"""

import os
import base64
import requests
import uuid
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from dotenv import load_dotenv
from pathlib import Path
from openai import OpenAI
import json

load_dotenv()

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Configuration
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
TRANSLATION_MODEL = os.getenv("TRANSLATION_MODEL", "openai")  # openai, nllb, olchiki

# Initialize OpenAI client
openai_client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

# Create audio output directory
AUDIO_DIR = Path(__file__).parent / "audio_output"
AUDIO_DIR.mkdir(exist_ok=True)

# Global translator instances (lazy loaded)
_nllb_translator = None
_olchiki_translator = None

def get_nllb_translator():
    """Lazy load NLLB translator"""
    global _nllb_translator
    if _nllb_translator is None:
        print("Loading NLLB translation model...")
        from local_translator import SanthaliTranslator
        _nllb_translator = SanthaliTranslator()
    return _nllb_translator

def get_olchiki_translator():
    """Lazy load Ol-Chiki translator"""
    global _olchiki_translator
    if _olchiki_translator is None:
        print("Loading Ol-Chiki Santhali model...")
        from olchiki_translator import OlChikiSanthaliTranslator
        _olchiki_translator = OlChikiSanthaliTranslator()
    return _olchiki_translator


print("=" * 50)
print("Santhali Translator Backend - Enhanced")
print("=" * 50)
print(f"Translation Model: {TRANSLATION_MODEL}")
print(f"Sarvam AI configured: {bool(SARVAM_API_KEY)}")
print(f"OpenAI configured: {bool(OPENAI_API_KEY)}")
print("=" * 50)


@app.route("/api/health", methods=["GET"])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "translation_model": TRANSLATION_MODEL,
        "openai_configured": bool(OPENAI_API_KEY),
        "sarvam_configured": bool(SARVAM_API_KEY),
        "available_models": ["openai", "nllb", "olchiki"]
    })


@app.route("/api/models", methods=["GET"])
def list_models():
    """List available translation models"""
    models = [
        {
            "id": "openai",
            "name": "OpenAI GPT-4",
            "description": "API-based translation using GPT-4",
            "script": "Ol-Chiki",
            "requires_api": True,
            "available": bool(OPENAI_API_KEY)
        },
        {
            "id": "nllb",
            "name": "Meta NLLB-200",
            "description": "Open-source multilingual model",
            "script": "Bengali",
            "requires_api": False,
            "available": True
        },
        {
            "id": "olchiki",
            "name": "Ol-Chiki Santhali",
            "description": "Specialized model for Santhali language",
            "script": "Ol-Chiki",
            "requires_api": False,
            "available": True
        }
    ]
    return jsonify({"models": models, "current": TRANSLATION_MODEL})


@app.route("/api/translate", methods=["POST"])
def translate_text():
    """
    Translate text to Santhali using selected model
    """
    try:
        data = request.json
        text = data.get("text", "")
        model = data.get("model", TRANSLATION_MODEL)  # Allow model selection
        
        if not text:
            return jsonify({"error": "No text provided"}), 400
        
        # Route to appropriate translator
        if model == "olchiki":
            result = translate_with_olchiki(text)
        elif model == "nllb":
            result = translate_with_nllb(text)
        else:  # openai
            result = translate_with_openai(text)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


def translate_with_openai(text):
    """Translate using OpenAI GPT-4"""
    if not openai_client:
        return {"success": False, "error": "OpenAI not configured"}
    
    try:
        response = openai_client.chat.completions.create(
            model="gpt-4o-mini",  # Using gpt-4o-mini (more accessible and faster)
            messages=[
                {
                    "role": "system",
                    "content": """You are a Santhali language translator. 
                    Translate the given text to Santhali (ᱥᱟᱱᱛᱟᱲᱤ) in Ol Chiki script.
                    Also provide a romanized (Latin script) version for pronunciation.
                    
                    Respond in JSON format:
                    {
                        "santhali": "ᱥᱟᱱᱛᱟᱲᱤ text in Ol Chiki",
                        "romanized": "santhali text in Latin",
                        "source_language": "detected language"
                    }"""
                },
                {"role": "user", "content": text}
            ],
            response_format={"type": "json_object"},
            temperature=0.3
        )
        
        result = json.loads(response.choices[0].message.content)
        
        return {
            "success": True,
            "translated_text": result.get("santhali", ""),
            "romanized_text": result.get("romanized", ""),
            "source_language": result.get("source_language", "Auto-detected"),
            "model": "OpenAI GPT-4o-mini",
            "script": "Ol-Chiki"
        }
        
    except Exception as e:
        return {"success": False, "error": f"OpenAI translation failed: {str(e)}"}


def translate_with_nllb(text):
    """Translate using Meta NLLB model"""
    try:
        translator = get_nllb_translator()
        santhali_text = translator.english_to_santhali(text)
        
        return {
            "success": True,
            "translated_text": santhali_text,
            "romanized_text": "",
            "source_language": "English",
            "model": "Meta NLLB-200",
            "script": "Bengali"
        }
        
    except Exception as e:
        return {"success": False, "error": f"NLLB translation failed: {str(e)}"}


def translate_with_olchiki(text):
    """Translate using Ol-Chiki Santhali model"""
    try:
        translator = get_olchiki_translator()
        result = translator.english_to_santhali(text)
        
        return {
            "success": True,
            "translated_text": result["santhali"],
            "romanized_text": result["romanized"],
            "source_language": "English",
            "model": "Ol-Chiki Santhali (anandohm)",
            "script": "Ol-Chiki"
        }
        
    except Exception as e:
        return {"success": False, "error": f"Ol-Chiki translation failed: {str(e)}"}


@app.route("/api/speech-to-text", methods=["POST"])
def speech_to_text():
    """Transcribe audio to text using Whisper"""
    if not openai_client:
        return jsonify({"success": False, "error": "OpenAI not configured"}), 400
    
    try:
        audio_file = request.files["audio"]
        
        # Save temporarily
        temp_path = AUDIO_DIR / f"temp_{uuid.uuid4()}.webm"
        audio_file.save(temp_path)
        
        # Transcribe
        with open(temp_path, "rb") as f:
            transcript = openai_client.audio.transcriptions.create(
                model="whisper-1",
                file=f,
                response_format="verbose_json"
            )
        
        # Clean up
        temp_path.unlink()
        
        return jsonify({
            "success": True,
            "text": transcript.text,
            "detected_language": transcript.language or "unknown"
        })
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/text-to-speech", methods=["POST"])
def text_to_speech():
    """Convert Santhali text to speech using Sarvam AI"""
    if not SARVAM_API_KEY:
        return jsonify({"success": False, "error": "Sarvam AI not configured"}), 400
    
    try:
        data = request.json
        santhali_text = data.get("text", "")
        romanized = data.get("romanized", "")
        
        if not santhali_text:
            return jsonify({"success": False, "error": "No text provided"}), 400
        
        # Use romanized for TTS if available, otherwise use Santhali
        tts_text = romanized if romanized else santhali_text
        
        # Call Sarvam AI TTS
        response = requests.post(
            "https://api.sarvam.ai/text-to-speech",
            headers={
                "Authorization": f"Bearer {SARVAM_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "text": tts_text,
                "language_code": "hi-IN",  # Use Hindi for Indian accent
                "speaker": "meera",
                "enable_preprocessing": True,
                "model": "bulbul:v1"
            }
        )
        
        if response.status_code == 200:
            result = response.json()
            audio_base64 = result.get("audios", [""])[0]
            
            # Save audio
            audio_filename = f"santhali_{uuid.uuid4()}.mp3"
            audio_path = AUDIO_DIR / audio_filename
            
            audio_data = base64.b64decode(audio_base64)
            with open(audio_path, "wb") as f:
                f.write(audio_data)
            
            return jsonify({
                "success": True,
                "audio_url": f"/audio/{audio_filename}",
                "format": "mp3"
            })
        else:
            return jsonify({
                "success": False,
                "error": f"Sarvam AI error: {response.status_code}"
            }), 500
            
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/process-manuscript", methods=["POST"])
def process_manuscript():
    """Full pipeline: translate + TTS"""
    try:
        data = request.json
        text = data.get("text", "")
        model = data.get("model", TRANSLATION_MODEL)
        
        if not text:
            return jsonify({"success": False, "error": "No text provided"}), 400
        
        # Translate
        translation_result = translate_text_internal(text, model)
        if not translation_result["success"]:
            return jsonify(translation_result), 500
        
        # Generate speech if Sarvam is configured
        audio_url = None
        if SARVAM_API_KEY:
            try:
                tts_result = generate_speech_internal(
                    translation_result["translated_text"],
                    translation_result.get("romanized_text", "")
                )
                audio_url = tts_result.get("audio_url")
            except:
                pass  # TTS is optional
        
        return jsonify({
            "success": True,
            "translated_text": translation_result["translated_text"],
            "romanized_text": translation_result.get("romanized_text", ""),
            "source_language": translation_result.get("source_language", ""),
            "model": translation_result.get("model", ""),
            "audio_url": audio_url
        })
        
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


def translate_text_internal(text, model):
    """Internal translation function"""
    if model == "olchiki":
        return translate_with_olchiki(text)
    elif model == "nllb":
        return translate_with_nllb(text)
    else:
        return translate_with_openai(text)


def generate_speech_internal(text, romanized=""):
    """Internal TTS function"""
    tts_text = romanized if romanized else text
    
    response = requests.post(
        "https://api.sarvam.ai/text-to-speech",
        headers={
            "Authorization": f"Bearer {SARVAM_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "text": tts_text,
            "language_code": "hi-IN",
            "speaker": "meera",
            "enable_preprocessing": True,
            "model": "bulbul:v1"
        }
    )
    
    if response.status_code == 200:
        result = response.json()
        audio_base64 = result.get("audios", [""])[0]
        
        audio_filename = f"santhali_{uuid.uuid4()}.mp3"
        audio_path = AUDIO_DIR / audio_filename
        
        audio_data = base64.b64decode(audio_base64)
        with open(audio_path, "wb") as f:
            f.write(audio_data)
        
        return {"audio_url": f"/audio/{audio_filename}"}
    
    raise Exception("TTS failed")


@app.route("/audio/<filename>")
def serve_audio(filename):
    """Serve audio files"""
    audio_path = AUDIO_DIR / filename
    if audio_path.exists():
        return send_file(audio_path, mimetype="audio/mpeg")
    return jsonify({"error": "Audio file not found"}), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=True)
