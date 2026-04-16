# Integrating Ol-Chiki Santhali Model

## 🎯 Overview

The `anandohm/01-chiki_Santhali` model from Hugging Face is now integrated into your Santhali Translator project. This specialized model provides authentic Santhali translation in the Ol-Chiki script (ᱥᱟᱱᱛᱟᱲᱤ).

## 📦 Installation Steps

### 1. Install Required Packages

```bash
pip install transformers torch sentencepiece protobuf
```

### 2. Test the Model

Run the test script to verify installation:

```bash
cd backend
python test_olchiki_model.py
```

This will:
- Download the model (first time only, ~200MB)
- Test translations
- Verify model integration

### 3. Start Enhanced Backend

Use the enhanced backend that supports all 3 models:

```bash
python app_enhanced.py
```

Or set environment variable to use specific model by default:

```bash
# In .env file
TRANSLATION_MODEL=olchiki   # Options: openai, nllb, olchiki
```

## 🔧 Available Translation Models

### 1. **OpenAI GPT-4** (Default)
- **Pros**: High quality, supports many languages, Ol-Chiki output
- **Cons**: Requires API key, costs money
- **Use when**: Best quality needed, API available

### 2. **Ol-Chiki Santhali** (Specialized)
- **Pros**: Free, specialized for Santhali, authentic Ol-Chiki
- **Cons**: Requires download (~200MB), CPU/GPU intensive
- **Use when**: Offline translation, authentic Santhali needed
- **Model**: anandohm/01-chiki_Santhali

### 3. **Meta NLLB-200** (Open-source)
- **Pros**: Free, supports 200+ languages
- **Cons**: Bengali script (not Ol-Chiki), large download
- **Use when**: Multiple language support needed

## 🚀 Usage

### Frontend

The UI now includes a model selector. Users can switch between models:

1. **OpenAI GPT-4** - API-based, Ol-Chiki
2. **Ol-Chiki Model** - Specialized, Free
3. **Meta NLLB** - Open-source, Bengali script

### Programmatic Usage

```python
from olchiki_translator import OlChikiSanthaliTranslator

# Initialize
translator = OlChikiSanthaliTranslator()

# Translate English to Santhali
result = translator.english_to_santhali("Hello, how are you?")
print(result['santhali'])     # ᱥᱟᱱᱛᱟᱲᱤ text in Ol-Chiki
print(result['romanized'])    # Romanized for pronunciation

# Translate Hindi to Santhali
result = translator.hindi_to_santhali("नमस्ते")
print(result['santhali'])

# Reverse translation (Santhali to English)
english = translator.santhali_to_english("ᱥᱟᱱᱛᱟᱲᱤ ᱯᱟᱹᱨᱥᱤ")
print(english)

# Get model info
info = translator.get_model_info()
print(info)
```

### API Usage

```bash
# Translate with specific model
curl -X POST http://localhost:5002/api/translate \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello", "model": "olchiki"}'

# List available models
curl http://localhost:5002/api/models

# Health check
curl http://localhost:5002/api/health
```

## 📁 Files Added

### Core Files
- `backend/olchiki_translator.py` - Ol-Chiki model wrapper
- `backend/app_enhanced.py` - Enhanced backend with 3 models
- `backend/test_olchiki_model.py` - Test script

### Updates
- `frontend/index.html` - Added model selector UI
- `backend/requirements.txt` - Update with dependencies

## 🔄 Switching Between Backends

### Standard Backend (OpenAI only)
```bash
python app.py
```

### Enhanced Backend (All 3 models)
```bash
python app_enhanced.py
```

### Local-only Backend (NLLB)
```bash
python app_local.py
```

## ⚙️ Configuration

Add to your `.env` file:

```env
# API Keys (optional)
OPENAI_API_KEY=your_key_here
SARVAM_API_KEY=your_key_here

# Default translation model
TRANSLATION_MODEL=olchiki   # openai, nllb, or olchiki

# Model cache directory (optional)
HF_HOME=./model_cache
```

## 🎯 Model Comparison

| Feature | OpenAI | Ol-Chiki | NLLB |
|---------|--------|----------|------|
| **Script** | Ol-Chiki ✓ | Ol-Chiki ✓ | Bengali |
| **Cost** | API fees | Free | Free |
| **Quality** | Excellent | Good | Good |
| **Speed** | Fast | Medium | Medium |
| **Offline** | ❌ | ✓ | ✓ |
| **Download** | - | ~200MB | ~2.4GB |

## 🐛 Troubleshooting

### Model download fails
```bash
# Set proxy if needed
export HTTP_PROXY=http://proxy:port
export HTTPS_PROXY=http://proxy:port
```

### Out of memory error
```python
# Use smaller batch size or reduce max_length
translator.translate(text, max_length=128)  # Default is 512
```

### Model not loading
```bash
# Clear cache and redownload
rm -rf ~/.cache/huggingface/
python test_olchiki_model.py
```

## 📚 Resources

- **Model**: https://huggingface.co/anandohm/01-chiki_Santhali
- **Ol-Chiki Script**: Unicode range U+1C50 to U+1C7F
- **Santhali Language**: ISO 639-3 code 'sat'

## 🎉 Next Steps

1. Run `test_olchiki_model.py` to verify installation
2. Start enhanced backend: `python app_enhanced.py`
3. Open frontend and select "Ol-Chiki Model"
4. Try translating text!

The Ol-Chiki model provides authentic Santhali translations for language preservation! 🌿
