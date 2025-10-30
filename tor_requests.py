import requests
import time
from requests.exceptions import RequestException

# Tor SOCKS5 proxy
proxies = {
    'http': 'socks5h://127.0.0.1:9050',
    'https': 'socks5h://127.0.0.1:9050'
}

# Send 100 requests to DuckDuckGo over Tor
for i in range(500):
    try:
        response = requests.get("https://duckduckgo.com", proxies=proxies, timeout=10)
        print(f"[{i+1}] Status: {response.status_code} | Length: {len(response.text)} characters")
    except RequestException as e:
        print(f"[{i+1}] Request failed: {e}")
    
    time.sleep(2)  # Delay between requests to allow circuit switching and avoid rate limits

