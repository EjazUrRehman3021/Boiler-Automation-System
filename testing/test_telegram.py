"""
Quick Telegram Bot Test Script
Sends a test alert to verify the bot is working.
"""
import requests
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from server.config import TELEGRAM_TOKEN, TELEGRAM_CHAT_ID

def test_telegram():
    print("=" * 50)
    print("  TELEGRAM BOT TEST")
    print("=" * 50)
    
    print(f"\n  Bot Token: {TELEGRAM_TOKEN[:15]}...{TELEGRAM_TOKEN[-5:]}")
    print(f"  Chat ID:   {TELEGRAM_CHAT_ID}")
    
    # Step 1: Verify bot is valid
    print("\n  [1/2] Checking bot info...")
    try:
        info_url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/getMe"
        info_resp = requests.get(info_url, timeout=10)
        info_data = info_resp.json()
        
        if info_data.get('ok'):
            bot_name = info_data['result'].get('first_name', 'Unknown')
            bot_username = info_data['result'].get('username', 'Unknown')
            print(f"  Bot Name:     {bot_name}")
            print(f"  Bot Username: @{bot_username}")
            print(f"  Status:       VALID")
        else:
            print(f"  ERROR: Bot token is INVALID!")
            print(f"  Response: {info_data}")
            return False
    except Exception as e:
        print(f"  ERROR: Cannot reach Telegram API - {e}")
        return False
    
    # Step 2: Send test message
    print("\n  [2/2] Sending test alert message...")
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        message = (
            "🚨 *BOILER ALERT TEST* 🚨\n\n"
            "This is a test message from your\n"
            "Industrial Boiler Automation System.\n\n"
            "📊 *Simulated Readings:*\n"
            "🌡 Temperature: 285°C (HIGH)\n"
            "⚡ Pressure: 14.5 bar (WARNING)\n"
            "💧 Water Level: 25% (LOW)\n"
            "🔥 Flame: ACTIVE\n\n"
            "⚙️ Efficiency: 4.2%\n"
            "🔴 Status: CRITICAL\n\n"
            "✅ If you received this, your alert system is working!"
        )
        
        payload = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": message,
            "parse_mode": "Markdown"
        }
        
        resp = requests.post(url, json=payload, timeout=10)
        result = resp.json()
        
        if result.get('ok'):
            msg_id = result['result']['message_id']
            print(f"  Message sent successfully!")
            print(f"  Message ID: {msg_id}")
            print(f"\n  CHECK YOUR TELEGRAM - you should see the alert!")
            return True
        else:
            error_desc = result.get('description', 'Unknown error')
            error_code = result.get('error_code', 'N/A')
            print(f"  FAILED to send message!")
            print(f"  Error Code: {error_code}")
            print(f"  Error: {error_desc}")
            
            if 'chat not found' in error_desc.lower():
                print(f"\n  FIX: Make sure you have started a chat with the bot first!")
                print(f"  Open Telegram > Search @{bot_username} > Click START")
            return False
            
    except Exception as e:
        print(f"  ERROR: {e}")
        return False


if __name__ == "__main__":
    success = test_telegram()
    print("\n" + "=" * 50)
    if success:
        print("  RESULT: TELEGRAM ALERTS ARE WORKING!")
    else:
        print("  RESULT: TELEGRAM ALERTS NEED FIXING!")
    print("=" * 50)
