# AgriHelper SMS - Farming Advisory System

An intelligent SMS-based farming advisory platform that provides knowledge, weather information, farming news, and expert guidance to farmers via SMS.

## Features

- **Multi-Language SMS Support**: Send farming advice in English, Shona, and Ndebele
- **SMS Gateway Integration**: Powered by Twilio for reliable SMS delivery
- **AI-Powered Chatbot**: OpenAI-based farming advice and knowledge base
- **Real-time Weather Data**: OpenWeatherMap integration for crop-specific recommendations
- **Farmer Profiles**: Track farmer information and farming preferences
- **Admin Dashboard**: Streamlit-powered dashboard for farm management
- **Broadcast Alerts**: Send farming alerts and news to multiple farmers in their language
- **Automatic Language Detection**: Detects farmer's language from incoming SMS
- **Scalable Architecture**: FastAPI backend with async support

## 🆓 Completely FREE & Open-Source Stack

**AgriHelper runs on 100% FREE services - No subscriptions or payments needed!**

### Stack Components:

| Component | Provider | Cost | Why? |
|-----------|----------|------|------|
| **SMS Gateway** | Africa's Talking (Sandbox) | FREE | Perfect for Africa, especially Zimbabwe |
| **AI Chatbot** | Ollama (LLaMA 2 local) | FREE | Run locally, no cloud dependency |
| **Weather API** | Open-Meteo | FREE | No API key needed, excellent Africa coverage |
| **Translation** | Google Translate API | FREE | Via googletrans library |
| **Dashboard** | Streamlit | FREE | Open source, easy to use |
| **Database** | SQLite | FREE | Included with Python |
| **Backend** | FastAPI | FREE | Open source, fast, modern |

**TOTAL COST: $0 🎉**

## Quick Start

### Prerequisites
- Python 3.9+
- (Optional) Ollama for local AI
- (Optional) Africa's Talking account for real SMS

### Installation

1. **Clone and Setup**
```bash
cd c:\Users\dell\Desktop\MVP
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

2. **Setup AI (Optional - for Real AI - Takes 5 mins)**

**Install Ollama (LOCAL AI - Completely FREE):**
- Download from: https://ollama.ai
- Install and run
- In terminal: `ollama pull llama2`
- Leave it running: `ollama serve`

**OR use OpenAI (Paid - Skip if using Ollama):**
```bash
# Copy and set OPENAI_API_KEY in .env
```

3. **Setup SMS Gateway (Optional - for Real SMS)**

**Use Africa's Talking (FREE):**
1. Sign up: https://africastalking.com/user/sign-up
2. Go to Sandbox mode
3. Copy API Key and Username to `.env`

**OR use Twilio (Paid - Skip if using Africa's Talking):**
```bash
# Get credentials and set TWILIO_* in .env
```

4. **Initialize Database**
```bash
python -c "from app.models import create_tables; create_tables()"
```

5. **Run Backend Server**
```bash
.venv/Scripts/uvicorn.exe app.main:app --reload
```

6. **Run Dashboard** (in another terminal)
```bash
.venv/Scripts/streamlit.exe run dashboard/app.py
```

### Access Points:
- **Backend API**: http://localhost:8000
- **Dashboard**: http://localhost:8501
- **API Docs**: http://localhost:8000/docs

### Working Without Any API Keys:

AgriHelper works with **ZERO API keys** configured:
- ✅ SMS: Uses MOCK mode (logs to console)
- ✅ AI: Uses Ollama local (or basic keywords)
- ✅ Weather: Uses Open-Meteo (no auth needed)
- ✅ Translation: Uses Google Translate (free)

## Project Structure

```
MVP/
├── app/                          # Backend application
│   ├── api/                      # API routes
│   │   ├── __init__.py
│   │   ├── sms_routes.py        # SMS webhook & messaging routes
│   │   ├── farmer_routes.py     # Farmer management routes
│   │   └── health.py            # Health check endpoint
│   ├── services/                # Business logic
│   │   ├── __init__.py
│   │   ├── sms_service.py       # SMS handling
│   │   ├── chatbot_service.py   # AI chatbot logic
│   │   ├── weather_service.py   # Weather API integration
│   │   └── farmer_service.py    # Farmer management
│   ├── models/                  # Database models
│   │   ├── __init__.py
│   │   ├── database.py          # Database connection
│   │   └── schemas.py           # SQLAlchemy models
│   ├── utils/                   # Utilities
│   │   ├── __init__.py
│   │   ├── logger.py            # Logging setup
│   │   └── validators.py        # Input validators
│   └── main.py                  # FastAPI app entry point
├── dashboard/                    # Streamlit frontend
│   ├── app.py                   # Main Streamlit app
│   ├── pages/                   # Dashboard pages
│   └── components/              # Reusable components
├── config/                       # Configuration
│   ├── __init__.py
│   └── settings.py              # App settings
├── tests/                        # Unit tests
│   ├── __init__.py
│   └── test_services.py
├── .github/
│   └── copilot-instructions.md  # Setup instructions
├── .env.example                 # Environment template
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## API Endpoints

### SMS Routes
- `POST /api/sms/webhook` - Incoming SMS webhook from Twilio
- `POST /api/sms/send` - Send SMS to farmer
- `GET /api/sms/languages` - Get supported languages
- `POST /api/sms/set-language/{phone_number}` - Set farmer's language preference
- `POST /api/sms/translate` - Translate message between languages

### Farmer Routes
- `GET /api/farmers` - List all farmers
- `POST /api/farmers` - Create new farmer
- `GET /api/farmers/{farmer_id}` - Get farmer details
- `PUT /api/farmers/{farmer_id}` - Update farmer

### Health
- `GET /health` - Health check endpoint

## Multi-Language Support

AgriHelper provides **SMS farming advice in 3 languages**:

- 🇬🇧 **English (en)** - International language
- 🇿🇼 **Shona (sn)** - ChiShona (Zimbabwe, Botswana)
- 🇿🇼 **Ndebele (nd)** - isiNdebele (Zimbabwe, South Africa)

### How Language Support Works:

1. **Farmer Registration**: Select preferred language (English, Shona, or Ndebele)
2. **Auto-Detection**: System detects incoming SMS language and updates farmer preference
3. **Automatic Translation**: All responses are translated to farmer's language
4. **Language-Specific AI**: Farming advice is generated in farmer's native language
5. **Broadcast Support**: Send messages to all farmers in their individual languages

### Using Language in API:

```bash
# Send SMS in specific language
curl -X POST "http://localhost:8000/api/sms/send" \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "+263712345678",
    "message": "How to improve maize yield?",
    "language": "sn"
  }'

# Get supported languages
curl "http://localhost:8000/api/sms/languages"

# Set farmer language preference
curl -X POST "http://localhost:8000/api/sms/set-language/%2B263712345678?language=sn"

# Translate message
curl -X POST "http://localhost:8000/api/sms/translate" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Water your crops regularly",
    "source_language": "en",
    "target_language": "sn"
  }'
```

## Environment Variables

See `.env.example` for all required configuration.

Key variables:
- `TWILIO_*` - Twilio credentials
- `OPENAI_API_KEY` - OpenAI API key
- `OPENWEATHER_API_KEY` - Weather API key
- `DATABASE_URL` - Database connection string

## Development

### Run Tests
```bash
pytest tests/
```

### Format Code
```bash
black app/ dashboard/
```

### Check Types
```bash
mypy app/
```

## Deployment

### Using Docker (Optional)
```bash
docker build -t agrihelper .
docker run -p 8000:8000 --env-file .env agrihelper
```

### Using Gunicorn (Production)
```bash
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app
```

## Contributing

1. Create a feature branch
2. Make your changes
3. Test thoroughly
4. Submit a pull request

## License

MIT License

## Support

For issues, questions, or feature requests, please open an issue.

---

**AgriHelper** - Empowering Farmers with Knowledge, One SMS at a Time.
