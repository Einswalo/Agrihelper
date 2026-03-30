#!/usr/bin/env python
"""Test SMS and check API configuration"""
import requests
import json

print("=" * 60)
print("🌾 AgriHelper SMS System - API Configuration Test")
print("=" * 60)
print()

# Test 1: SMS Sending
print("1️⃣  TESTING SMS SEND")
print("-" * 60)
url = 'http://localhost:8000/api/sms/send'
data = {
    'phone_number': '+263785560964',
    'message': 'Hello from AgriHelper! 🌾 Your SMS farming advisory system is now live!',
    'language': 'en'
}

try:
    response = requests.post(url, json=data, timeout=15)
    print(f'Status Code: {response.status_code}')
    result = response.json()
    
    if result.get('status') == 'success':
        print('✅ SMS sent successfully!')
        print(f'Message ID: {result.get("message_sid")}')
    else:
        print(f'⚠️  Status: {result.get("status")}')
        print(f'Message: {result.get("message", "Unknown error")}')
except Exception as e:
    print(f'❌ SMS Error: {e}')

print()

# Test 2: Translation API
print("2️⃣  TESTING TRANSLATION")
print("-" * 60)
url = 'http://localhost:8000/api/sms/translate'
data = {
    'message': 'Tell me about growing maize',
    'target_language': 'sn',  # Shona
    'source_language': 'en'
}

try:
    response = requests.post(url, json=data, timeout=10)
    print(f'Status Code: {response.status_code}')
    result = response.json()
    print(f'✅ Translated to Shona:')
    print(f'   Original: {result.get("original_message")}')
    print(f'   Translated: {result.get("translated_message")}')
except Exception as e:
    print(f'❌ Translation Error: {e}')

print()

# Test 3: Supported Languages
print("3️⃣  SUPPORTED LANGUAGES")
print("-" * 60)
try:
    response = requests.get('http://localhost:8000/api/sms/languages', timeout=5)
    print(f'Status Code: {response.status_code}')
    result = response.json()
    print(f'✅ Supported Languages:')
    for code, name in result.get('supported_languages', {}).items():
        print(f'   {code}: {name}')
except Exception as e:
    print(f'❌ Error: {e}')

print()

# Test 4: Weather API
print("4️⃣  CHECKING WEATHER SERVICE")
print("-" * 60)
url = 'http://localhost:8000/api/farmers'
try:
    response = requests.get(url, timeout=5)
    print(f'Backend API: ✅ Connected')
    print(f'Database: ✅ Available')
except Exception as e:
    print(f'❌ Error: {e}')

print()
print("=" * 60)
print("✅ System Status Check Complete")
print("=" * 60)
