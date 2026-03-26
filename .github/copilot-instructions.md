<!-- AgriHelper SMS System - Workspace Setup Instructions -->

# AgriHelper SMS Farming Advisory System

## Project Overview
A comprehensive SMS-based farming advisory platform that provides agricultural knowledge, real-time weather information, farming news, and expert guidance to farmers via SMS using Twilio, AI chatbot, and weather APIs.

## Setup Checklist

- [x] Verify copilot-instructions.md file is created
- [x] Scaffold project structure with Python backend, API routes, and Streamlit dashboard
- [x] Customize project files and create core modules
- [x] Install required dependencies (Twilio, OpenAI, FastAPI, Streamlit, etc.)
- [x] Create and run development task
- [x] Launch project

## Tech Stack
- **Backend**: FastAPI (Python)
- **SMS Gateway**: Twilio
- **AI/Chatbot**: OpenAI API
- **Weather Data**: OpenWeatherMap API
- **Dashboard**: Streamlit
- **Database**: SQLite (development), PostgreSQL (production)
- **Task Queue**: Celery (optional for scaling)

## Environment Variables Required
- `TWILIO_ACCOUNT_SID`
- `TWILIO_AUTH_TOKEN`
- `TWILIO_PHONE_NUMBER`
- `OPENAI_API_KEY`
- `OPENWEATHER_API_KEY`
- `DATABASE_URL`

## Key Features to Build
1. SMS message parsing and routing
2. AI-powered chatbot for farming advice
3. Weather integration for crop-specific recommendations
4. Farmer profile management
5. News/Alert broadcasting
6. Admin Streamlit dashboard
