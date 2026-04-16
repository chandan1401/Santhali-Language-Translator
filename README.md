# Santhali Translator

English to Santhali translation with Text-to-Speech powered by AI.

## Architecture

```
English Text → AI Translation → Santhali Text → Sarvam AI TTS → Audio Output
```

## Setup

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure API keys
copy .env.example .env
# Edit .env and add your API keys
```

### 2. Get API Keys

#### Sarvam AI (Text-to-Speech)
1. Go to https://sarvam.ai/
2. Sign up and get API key
3. Add to `.env` as `SARVAM_API_KEY`

#### OpenAI (Translation)
1. Go to https://platform.openai.com/api-keys
2. Create new API key
3. Add to `.env` as `OPENAI_API_KEY`

### 3. Run the Application

```bash
# Terminal 1: Start backend
cd backend
python app.py
# Server runs on http://localhost:5002

# Terminal 2: Serve frontend
cd frontend
# Use any static server, e.g.:
python -m http.server 8080
# Open http://localhost:8080
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Check API status |
| `/api/translate` | POST | Translate English to Santhali |
| `/api/text-to-speech` | POST | Convert Santhali text to speech |
| `/api/process-manuscript` | POST | Complete pipeline (translate + TTS) |
| `/api/audio/<filename>` | GET | Serve generated audio files |

## Features

- ✅ English to Santhali translation
- ✅ Ol Chiki script support (ᱚᱞ ᱪᱤᱠᱤ)
- ✅ Text-to-Speech via Sarvam AI
- ✅ Real-time pipeline visualization
- ✅ Audio playback in browser
- ✅ Fallback translation for testing

## Santhali Language

Santhali (ᱥᱟᱱᱛᱟᱲᱤ) is an Austroasiatic language spoken by about 7 million Santhal people in India, Bangladesh, and Nepal. It uses the Ol Chiki script (ᱚᱞ ᱪᱤᱠᱤ), created in 1925.

## License

MIT
