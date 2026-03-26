# 🆓 AgriHelper FREE STACK - Complete Setup Guide

## ✅ What You Get (All FREE)

- SMS farming advice via text message
- AI-powered chatbot that learns about your farm
- Real-time weather data
- Multi-language support (English, Shona, Ndebele)
- Farmer management dashboard
- **Cost: $0** 🎉

---

## 🚀 Quick Start (5 minutes)

### STEP 1: Backend Ready? ✅
Backend is already running at `http://localhost:8000`

### STEP 2: Test Without Any Configuration
The system works out-of-the-box with:
- ✅ **MOCK SMS** (logs to console instead of sending)
- ✅ **System SMS** (uses basic farming keywords)
- ✅ **Open-Meteo Weather** (no auth needed)
- ✅ **Google Translate** (free)

### STEP 3: Start Dashboard
```bash
cd c:\Users\dell\Desktop\MVP
.venv/Scripts\streamlit.exe run dashboard/app.py
```

The dashboard opens at `http://localhost:8501`

---

## 🎯 Optional: Add Real Features (20 minutes each)

### Option A: Add Real AI (Ollama - LOCAL & FREE)

**Step 1: Install Ollama**
- Download: https://ollama.ai/download
- Install and run the installer
- Restart your computer (if needed)

**Step 2: Download AI Model**
Open Command Prompt and run:
```bash
ollama pull llama2
```
(This downloads ~4GB - be patient!)

**Step 3: Start Ollama Server**
```bash
ollama serve
```
Leave this running. You should see:
```
time=... level=INFO msg="Listening on 127.0.0.1:11434"
```

**Step 4: Test It**
Your AI is ready! The system auto-detects it.

Send a message to a farmer and watch the AI respond in plain text!

---

### Option B: Add Real SMS (Africa's Talking - FREE for Testing)

**Step 1: Create Account**
1. Go to: https://africastalking.com/user/sign-up
2. Sign up with your email
3. Verify email

**Step 2: Get Sandbox Credentials**
1. Log in to dashboard
2. Go to **Settings** → **API Keys**
3. Copy: **API Key**, **Username**

**Step 3: Update .env**
Edit `c:\Users\dell\Desktop\MVP\.env`:
```
SMS_GATEWAY=africas_talking
AFRICAS_TALKING_API_KEY=your_api_key_here
AFRICAS_TALKING_USERNAME=your_username_here
```

**Step 4: Restart Backend**
- Stop current backend (Ctrl+C)
- Start new backend:
```bash
.venv/Scripts\uvicorn.exe app.main:app --reload
```

**Step 5: Send Test SMS**
In dashboard, register farmer with +263712345678 and send test message.

Check Africa's Talking dashboard to see SMS delivery!

---

### Option C: Add Real Weather (Already Working! 🎉)

Weather API already configured!
- Uses Open-Meteo (completely free)
- No API key needed
- Works for all countries

Just try sending "What's the weather?" to a farmer

---

## 📊 Architecture

```
Your Machine
├── FastAPI Backend (Port 8000)
│   ├── SMS Service (Africa's Talking or MOCK)
│   ├── AI Service (Ollama local or keyword-based)
│   ├── Weather Service (Open-Meteo - always free)
│   ├── Translation Service (Google Translate)
│   └── Database (SQLite local)
│
├── Streamlit Dashboard (Port 8501)
│   └── Communicates with Backend
│
└── Ollama (Port 11434) - Optional
    └── Provides local AI
```

---

## 🧪 Test Everything

### Test SMS (Without Sending Real SMS)
```bash
curl -X POST "http://localhost:8000/api/sms/send" \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "+263712345678",
    "message": "How to grow maize?",
    "language": "en"
  }'
```

### Test Weather
```bash
curl "http://localhost:8000/api/sms/languages"
```

### Test Farmer Management
```bash
curl -X POST "http://localhost:8000/api/farmers" \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "+263712345678",
    "name": "Tinaye",
    "location": "Harare",
    "crops": "Maize,Tomato",
    "language": "sn"
  }'
```

---

## 📱 Using the Dashboard

### Register Farmers
1. Go to Dashboard
2. Click **Manage Farmers**
3. Fill in details
4. Select language (English, Shona, or Ndebele)
5. Click **Register**

### Send Messages
1. Click **Send Messages**
2. Select farmer
3. Type message (in English)
4. Choose language (Auto = farmer's language)
5. Send!

### Broadcast
1. Click **Send Messages**
2. Check "Send to All Farmers"
3. Message goes to everyone in THEIR language!

---

## 🐛 Troubleshooting

### Backend won't start?
```bash
# Check if port 8000 is available
netstat -ano | findstr :8000

# Use different port if needed
.venv\Scripts\uvicorn.exe app.main:app --port 8001
```

### Ollama not detected?
```bash
# Make sure Ollama is running:
# 1. Check taskbar (Ollama icon should be there)
# 2. Or run manually: ollama serve

# Test Ollama is running:
curl http://localhost:11434/api/tags
```

### SMS not sending?
1. Check backend logs (you'll see [MOCK] prefix)
2. Add real Africa's Talking credentials to .env
3. Restart backend
4. Try again

### Weather not working?
1. Check internet connection
2. Try this: `curl https://api.open-meteo.com/v1/forecast?latitude=-17.8&longitude=31.0&current=temperature_2m`
3. Should return JSON weather data

---

## 📈 Next Steps

### When You're Ready to Deploy:
1. **Switch from Africa's Talking Sandbox to Production**
   - Upgrade account (add phone number verification)
   - Pay for credits (~$0.05 per SMS)
   - Huge coverage in Africa!

2. **Use Groq API for Faster AI** (Optional)
   - Free tier: Unlimited requests
   - Website: https://console.groq.com
   - Much faster than local Ollama

3. **Deploy to Cloud**
   - Heroku, Railway, Render (free tier)
   - AWS, Google Cloud (for scale)
   - Keep local Ollama or switch to cloud AI

---

## 💡 Pro Tips

1. **Local Offline Mode:**
   - Ollama runs offline (just needs weights downloaded once)
   - Great for areas with unstable internet
   - Only need internet for SMS and weather

2. **Performance:**
   - First request to Ollama may be slow (~5 seconds)
   - After that, responses are fast
   - More powerful machine = faster responses

3. **Cost Optimization:**
   - Sandbox SMS: FREE (100-200/month)
   - Production SMS: ~$0.05/SMS
   - For 1000 farmers getting 1 message/week: ~$40/month

4. **Scale Up Later:**
   - Start with local Ollama + Mock SMS
   - Add Africa's Talking when ready
   - Switch to different providers as needed

---

## ✨ Features by Mode

### Mode 1: Demo Mode (Everything Works!)
- Phone: None
- Weather: ✅ Real
- AI: ✅ Basic keywords
- SMS: ✅ MOCK (logs to console)
- Cost: **$0**

### Mode 2: AI Mode (Add Ollama)
- Phone: None  
- Weather: ✅ Real
- AI: ✅ LLaMA 2 (powerful!)
- SMS: ✅ MOCK
- Cost: **$0**

### Mode 3: Production Mode (Everything Real)
- Phone: Farmers receive real SMS!
- Weather: ✅ Real
- AI: ✅ LLaMA 2 or OpenAI
- SMS: ✅ Africa's Talking
- Cost: **~$40/month for 1000 farmers**

---

## 🎉 You're All Set!

Your AgriHelper system is ready to:
- ✅ Help farmers with agricultural advice
- ✅ Provide real-time weather info
- ✅ Respond in local languages
- ✅ Send SMS via Africa's Talking
- ✅ Run completely FREE today
- ✅ Scale to production when ready

**Start using the dashboard and enjoy! 🚜**
