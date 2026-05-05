from flask import Flask, request, jsonify
from insightface.app import FaceAnalysis
from qdrant_client import QdrantClient
from qdrant_client.http import models
import cx_Oracle
import numpy as np
import time
import base64
import cv2
import os
import matplotlib.pyplot as plt
from dotenv import load_dotenv

app = Flask(__name__)

QDRANT_COLLECTION_NAME = "faces_collection"

# ------------------ INIT QDRANT ---------------------
os.environ["NO_PROXY"] = "localhost,127.0.0.1"
qdrant_client = QdrantClient(host="localhost", port=6333, timeout=60)
#collection_name = "faces_db"

# Load antelopeV2 model suite 
face_analyzer = FaceAnalysis(name='antelopev2', root='.', providers=['CPUExecutionProvider'])
face_analyzer.prepare(ctx_id=0)

conn = cx_Oracle.connect("kpmg", "Password", "HISTDB")

load_dotenv()

# load from env var / config file
API_KEY = os.getenv('APP_API_KEY')

if not API_KEY:
    raise ValueError("The APP_API_KEY environment variable is not set!")

def recognize_face_qdrant(img, employee_id, qdrant_client, face_analyzer, threshold, collection_name=QDRANT_COLLECTION_NAME):
    
    print("🧠 Starting recognition on image......")

    faces = face_analyzer.get(img)

    if not faces:
        print("😶 No faces found.")
        return {"Status": "No face detected"}
    # if len(faces)>1:
    #     print("Multiple faces detected!")
    #     return {"Status": "Multiple faces detected!"}

    # Normalize the embedding
    emb = faces[0].embedding.astype('float32').reshape(1, -1)
    emb = emb / np.linalg.norm(emb, axis=1, keepdims=True)

    search_result = qdrant_client.scroll(
       collection_name=collection_name,
       scroll_filter=models.Filter(
        must=[
            models.FieldCondition(
                key="cust_id",
                match=models.MatchValue(value=employee_id),
                )
             ]
        ),
        limit=1,
        with_vectors=True,
        )
    
    if search_result[0]:     # If points were found
        point = search_result[0][0]     # Get the first point
        emb2= point.vector
    else:
        return {"Status":"Employee ID  not found"}
    
    cosine_similarity=np.dot(emb[0],emb2)

    if(cosine_similarity>=threshold):
        return {"Status":"Successfull",
                "Similarity":cosine_similarity
                }
    else:
        return {"Status":"111",
                "Similarity":cosine_similarity
                }

@app.route('/verify', methods=['POST'])
def verify_employee():
    # Check API key
    key = request.headers.get("x-api-key")
    if key != API_KEY:
        return jsonify({"error": "Unauthorized"}), 401

    # Get JSON data 
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request must be JSON"}), 400

    employee_id = data.get("employee_id")
    image_b64 = data.get("image_b64")
    
    if not employee_id or not image_b64:
        return jsonify({"error": "Missing employee_id or image_b64"}), 400

    try:
        # Decode base64 to image
        image_bytes = base64.b64decode(image_b64)
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            return jsonify({"error": "Invalid image data"}), 400
    except Exception as e:
        raise ValueError(f"Image processing error: {str(e)}")

    # Run your check function
    start = time.time()
    result = recognize_face_qdrant(img, employee_id, qdrant_client, face_analyzer, threshold=0.5, collection_name=QDRANT_COLLECTION_NAME)
    end = time.time()

    #Encoding the image for blob storage
    success, encoded_image = cv2.imencode('.jpg', img)
    if success:
        image=encoded_image.tobytes()
    else:
        raise ValueError("Image encoding failed")
    
    punch_status=result["Status"]
    if("Similarity" in result.keys()):
        similarity=result["Similarity"]
    else:
        similarity=None
    time_taken=end-start
    
    sql = """
            INSERT INTO ai_facematch_log_auditpunching2(employee_id, image, punch_status, similarity, time_taken)
            VALUES(:employee_id, :image, :punch_status, :similarity, :time_taken )
            """  
    params={
            'employee_id':employee_id,
            'image':image,
            'punch_status':punch_status,
            'similarity':similarity,
            'time_taken':time_taken
    }

    print("Inserting.....")
    cursor = conn.cursor()

    try:
        cursor.execute(sql, params)
        conn.commit()
        print("Inserted!")
    except Exception as e:
        conn.rollback()
        print(f"Error: {e}")
    cursor.close()

    return jsonify(result)

# ------------------ MAIN ----------------------------
if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)