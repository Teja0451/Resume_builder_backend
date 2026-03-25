import requests
import json
import time

# Use a timestamp for a unique email
ts = int(time.time())
email = f"tester_{ts}@demo.com"
password = "Password123!"

url = "http://localhost:8000/auth/signup"
data = {
    "email": email,
    "password": password,
    "role": "seeker"
}

print(f"Attempting signup for: {email}")

try:
    response = requests.post(url, json=data)
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
except Exception as e:
    print(f"Error: {e}")
