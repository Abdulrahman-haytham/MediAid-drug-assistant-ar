import os
import sys
import requests
from dotenv import load_dotenv

# Force UTF-8 encoding for stdout/stderr to avoid UnicodeEncodeError on Windows
if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')
if sys.stderr.encoding.lower() != 'utf-8':
    sys.stderr.reconfigure(encoding='utf-8')

# Load environment variables
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

print(f"🔑 Checking API Key... {'Found' if api_key else 'Not Found'}")

# 1. Test Google connectivity
print("\n🌐 Testing Google connectivity...")
try:
    requests.get("https://www.google.com", timeout=5)
    print("✅ Google is reachable (Internet OK)")
except Exception as e:
    print(f"❌ Google unreachable: {e}")

# 2. Test Groq API connectivity
print("\n🤖 Testing Groq API connectivity...")
headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}
try:
    # Use a lightweight endpoint to check auth
    response = requests.get("https://api.groq.com/openai/v1/models", headers=headers, timeout=10)
    
    if response.status_code == 200:
        print("✅ Groq API is reachable and Key is valid!")
        print("   (Connection success)")
        # Print available models just to be sure
        models = response.json().get('data', [])
        model_ids = [m['id'] for m in models if 'llama-3.3' in m['id']]
        if model_ids:
            print(f"   Available Llama 3.3 models: {', '.join(model_ids)}")
        else:
            print("   (Note: No specific Llama 3.3 models found in the list, but API is working)")
            
    elif response.status_code == 401:
        print("❌ Error 401: Unauthorized (Check your API Key in .env)")
    elif response.status_code == 403:
        print("❌ Error 403: Forbidden (Access Denied)")
        print("   👉 Most likely: Region blocked. Turn on VPN (USA/Europe).")
    else:
        print(f"❌ Error {response.status_code}: {response.text}")
except Exception as e:
    print(f"❌ Groq API unreachable (Connection Error): {e}")
