import requests
import base64
import json

API_URL = "http://10.6.16.73:5000/verify"
API_KEY = "1234"
employee_id = "08120022469025"
image_path = r"D:\JPS\Customer_Deduplication_project\test_images\existing\settlement_jul1-aug6\08120022469025.jpg"

# Read and encode image as base64
with open(image_path, "rb") as f:
    image_bytes = f.read()
    image_b64 = base64.b64encode(image_bytes).decode('utf-8')

# Prepare payload
data = {
    "employee_id": employee_id,
    "image_b64": image_b64
}
headers = {"x-api-key": API_KEY}

# Send request
response = requests.post(API_URL, json=data, headers=headers)

print(response)

try:
    result=response.json()
    print(json.dumps(result,indent=2))
except:
    print(response.text)