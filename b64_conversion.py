import base64

employee_id = "343629"
image_path = r"C:\Users\397613\Downloads\test10.bmp"

# Read and encode image as base64
with open(image_path, "rb") as f:
    image_bytes = f.read()
    image_b64 = base64.b64encode(image_bytes).decode('utf-8')

print(image_b64)