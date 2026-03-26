#!/usr/bin/env python
"""Debug dashboard and API connection"""
import sys
import os

print(f"Current working directory: {os.getcwd()}")
print(f"Python executable: {sys.executable}")
print()

# Try to import and test the app
os.chdir('c:\\Users\\dell\\Desktop\\MVP')
sys.path.insert(0, 'c:\\Users\\dell\\Desktop\\MVP')

print("Testing backend connection...")
import requests

try:
    response = requests.get('http://localhost:8000/api/farmers', timeout=5)
    print(f"✅ API Response: {response.status_code}")
    data = response.json()
    print(f"Farmers returned: {len(data)}")
    print(f"Data: {data}")
except Exception as e:
    print(f"❌ Error: {e}")
