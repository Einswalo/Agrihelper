#!/usr/bin/env python
"""Test backend and dashboard connectivity"""
import requests
import json

print('🔍 Checking backend connectivity...')
print()

# Test health endpoint
try:
    health_response = requests.get('http://localhost:8000/health', timeout=5)
    print(f'✅ Backend Health: {health_response.status_code}')
    if health_response.status_code == 200:
        print('   Backend is responding!')
    else:
        print('   Backend health check failed')
except Exception as e:
    print(f'❌ Backend health check error: {e}')

print()

# Test farmers endpoint
try:
    farmers_response = requests.get('http://localhost:8000/api/farmers', timeout=5)
    print(f'✅ Farmers API: {farmers_response.status_code}')
    farmers_data = farmers_response.json()
    print(f'   Found {len(farmers_data)} farmers in database')
    if farmers_data:
        for i, farmer in enumerate(farmers_data[:3]):
            print(f'   Farmer {i+1}: {farmer}')
except Exception as e:
    print(f'❌ Farmers API error: {e}')

print()

# Test dashboard connection
try:
    dashboard_response = requests.get('http://localhost:8501', timeout=5)
    print(f'✅ Dashboard: {dashboard_response.status_code}')
    print('   Dashboard is running')
except Exception as e:
    print(f'❌ Dashboard error: {e}')
