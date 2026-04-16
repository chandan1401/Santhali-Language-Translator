# Santhali Translator - Quick Start Guide

## Choose Your Version

### 🌍 Multilingual Version (NEW - Recommended)
**Supports 200+ languages → Santhali**

```bash
# 1. Install dependencies
cd backend
pip install -r requirements.txt

# 2. Run backend
python app_multilingual.py

# 3. Run frontend (new terminal)
cd frontend
python -m http.server 8080

# 4. Open browser
# http://localhost:8080
```

**Or use the batch file** (Windows):
```bash
.\start_multilingual.bat
```

---

### 🔹 English-Only Version (Original)

**Option A: OpenAI (Best quality for Ol Chiki script)**
```bash
cd backend
python app.py
```

**Option B: Local NLLB (Free, no API key needed)**
```bash
cd backend
python app_local.py
```

---

## Supported Input Languages (Multilingual Version)

✅ **European**: English, Spanish, French, German, Italian, Portuguese, Dutch, Russian, Polish, Swedish, Norwegian, Finnish, Greek, Turkish, and more...

✅ **Asian**: Hindi, Bengali, Tamil, Telugu, Kannada, Malayalam, Marathi, Gujarati, Punjabi, Urdu, Nepali, Chinese, Japanese, Korean, Thai, Vietnamese, Indonesian, and more...

✅ **Middle Eastern**: Arabic, Persian, Hebrew, Kurdish, and more...

✅ **African**: Swahili, Somali, Amharic, and more...

✅ **Total**: 200+ languages

---

## Translation Examples

### Input → Santhali

```
English: "Hello, how are you?"
→ ᱟᱢ ᱪᱮᱫ ᱞᱮᱠᱟ ᱢᱮᱱᱟᱢᱟ?

Spanish: "Hola, ¿cómo estás?"
→ ᱡᱚᱦᱟᱨ, ᱟᱢ ᱪᱮᱫ ᱞᱮᱠᱟ ᱢᱮᱱᱟᱢᱟ?

Hindi: "नमस्ते, आप कैसे हैं?"
→ ᱡᱚᱦᱟᱨ, ᱟᱢ ᱪᱮᱫ ᱞᱮᱠᱟ ᱢᱮᱱᱟᱢᱟ?

French: "Bonjour, comment allez-vous?"
→ ᱡᱚᱦᱟᱨ, ᱟᱢ ᱪᱮᱫ ᱞᱮᱠᱟ ᱢᱮᱱᱟᱢᱟ?

Chinese: "你好吗？"
→ ᱟᱢ ᱵᱟᱹᱲᱛᱤ ᱠᱟᱱᱟᱢ?
```

---

## API Keys (Optional)

### For Text-to-Speech (Sarvam AI)

1. Sign up at https://sarvam.ai/
2. Get API key
3. Create `backend/.env`:
   ```
   SARVAM_API_KEY=your_key_here
   ```

**Note**: Translation works without any API keys!

---

## System Requirements

- **Python**: 3.8 or higher
- **RAM**: 4GB minimum, 8GB recommended
- **Disk**: 3GB (for model download)
- **Internet**: Required for first-time model download

---

## Troubleshooting

### "Model downloading is slow"
- First run downloads ~2.4GB model
- Subsequent runs use cached model
- Be patient (5-10 minutes on slow connections)

### "Out of memory"
- Close other applications
- Use smaller model variant
- Restart Python interpreter

### "Translation quality is poor"
- Santhali is a low-resource language
- Quality varies by source language
- English and Hindi produce best results

---

## For Developers

**Full documentation**: See `MULTILINGUAL_ARCHITECTURE.md`

**Architecture**:
```
Input → Language Detection → Translate to English → 
Translate to Santhali → Text-to-Speech → Audio
```

**API Endpoints**:
- `POST /api/translate` - Main translation
- `POST /api/detect-language` - Detect input language
- `POST /api/process-full` - Complete pipeline
- `GET /api/supported-languages` - List languages
- `GET /api/metrics` - Performance stats

---

## Support

**Issues**: Create GitHub issue
**Docs**: See README.md and MULTILINGUAL_ARCHITECTURE.md
**Community**: Santhali language preservation

---

**Built for Santhali language preservation** 🙏
