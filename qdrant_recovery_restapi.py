import requests

HOST = "http://localhost:6333"
COLLECTION = "faces_db_new_final"
API_KEY = "rn3"
SNAPSHOT_FILE = r"D:\Projects\01. Face Recognition\Audit Punching\Audit_punching_api\To move\faces_db-4578755965683006-2025-09-15-06-28-09.snapshot"

url = f"{HOST}/collections/{COLLECTION}/snapshots/upload?priority=snapshot"
headers = {"api-key": API_KEY}

with open(SNAPSHOT_FILE, "rb") as f:
    files = {"snapshot": (SNAPSHOT_FILE, f)}
    response = requests.post(url, headers=headers, files=files)

print("Status:", response.status_code)
print("Response:", response.text)