#!/usr/bin/env python
"""Debug Africa's Talking SMS connection"""
import africastalking
import sys

print("🔍 Debugging Africa's Talking Connection...")
print()

# Your credentials
USERNAME = 'Hussie Chimz'
API_KEY = 'atsk_ccf0f6877b743129cad7e48fdca2e89bec1f52aca8da1e80ba73e7130048704753f17171'
PHONE = '+263785560964'

print(f"Username: {USERNAME}")
print(f"API Key: {API_KEY[:20]}...")
print(f"Test Phone: {PHONE}")
print()

try:
    print("1️⃣  Initializing Africa's Talking...")
    africastalking.initialize(USERNAME, API_KEY)
    print("   ✅ Initialized")
    print()
    
    print("2️⃣  Sending test SMS...")
    sms = africastalking.SMS
    response = sms.send("Test SMS from AgriHelper", [PHONE])
    
    print("   Response received:")
    print(f"   {response}")
    print()
    
    # Parse response
    if 'SMSMessageData' in response:
        print("3️⃣  Parsing response...")
        msg_data = response['SMSMessageData']
        
        if 'Recipients' in msg_data and msg_data['Recipients']:
            recipient = msg_data['Recipients'][0]
            status_code = recipient.get('statusCode')
            message_id = recipient.get('messageId')
            status = recipient.get('status')
            
            print(f"   Status Code: {status_code}")
            print(f"   Message ID: {message_id}")
            print(f"   Status: {status}")
            print()
            
            if status_code == 101:
                print("✅ SMS SENT SUCCESSFULLY!")
            else:
                print(f"❌ SMS Failed: {status}")
        else:
            print("❌ No recipients in response")
    else:
        print("❌ Unexpected response format")
        print(f"Keys: {response.keys()}")
        
except Exception as e:
    print(f"❌ ERROR: {e}")
    print()
    print("Troubleshooting steps:")
    print("1. Verify API key is correct")
    print("2. Verify username matches Africa's Talking account")
    print("3. Check if sandbox account has SMS sending enabled")
    print("4. Ensure phone number format is correct (+263...)")
    import traceback
    traceback.print_exc()
