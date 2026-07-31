import base64
import json
import numpy as np
import cv2
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Try to import face_recognition for high-accuracy deep learning matching
try:
    import face_recognition
    HAS_FACE_REC = True
except ImportError:
    HAS_FACE_REC = False

app = FastAPI(title="Paypo Face ID Strict Authentication Microservice")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Vector DB to store face embeddings in-memory
# Schema: { username: { "embedding": np.array, "cascade_features": list } }
face_vectors_db = {}

class FaceRegisterRequest(BaseModel):
    username: str
    image_base64: str

class FaceLoginRequest(BaseModel):
    image_base64: str

# Load OpenCV Haar Cascade for face detection fallback
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

def decode_base64_image(image_base64_str: str):
    try:
        if "data:image" in image_base64_str:
            image_base64_str = image_base64_str.split(",")[1]
        img_data = base64.b64decode(image_base64_str)
        nparr = np.frombuffer(img_data, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        return img
    except Exception:
        raise HTTPException(status_code=400, detail="Tasvir formatini o'qishda xatolik!")

@app.post("/api/register-face")
async def register_face(req: FaceRegisterRequest):
    img = decode_base64_image(req.image_base64)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # 1. Detect if a face actually exists in the image
    faces = face_cascade.detectMultiScale(gray, 1.1, 4)
    if len(faces) == 0:
        raise HTTPException(status_code=400, detail="Yuz aniqlanmadi, qayta urinib ko'ring!")

    # 2. Extract embedding or features
    if HAS_FACE_REC:
        rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        encodings = face_recognition.face_encodings(rgb_img)
        if len(encodings) > 0:
            face_vectors_db[req.username] = {
                "embedding": encodings[0].tolist(),
                "method": "deep_learning"
            }
            return {"status": "success", "message": f"{req.username} yuz embeddinglari saqlandi!"}

    # 3. Fallback: Save average color histogram & coordinates of the face for strict matching
    (x, y, w, h) = faces[0]
    face_roi = gray[y:y+h, x:x+w]
    resized_roi = cv2.resize(face_roi, (64, 64))
    face_vectors_db[req.username] = {
        "embedding": resized_roi.flatten().tolist(),
        "method": "histogram"
    }
    return {"status": "success", "message": f"{req.username} yuzi (Haar Cascade) ro'yxatga olindi!"}

@app.post("/api/face-login")
async def face_login(req: FaceLoginRequest):
    img = decode_base64_image(req.image_base64)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Detect face
    faces = face_cascade.detectMultiScale(gray, 1.1, 4)
    if len(faces) == 0:
        raise HTTPException(status_code=401, detail="Kadrda yuz aniqlanmadi!")

    if not face_vectors_db:
         raise HTTPException(status_code=401, detail="Tizimda ro'yxatdan o'tgan xodimlar topilmadi!")

    # Perform strict matching against registered users
    best_match_username = None
    highest_similarity = 0.0

    if HAS_FACE_REC:
        rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        unknown_encodings = face_recognition.face_encodings(rgb_img)
        if len(unknown_encodings) > 0:
            unknown_enc = unknown_encodings[0]
            for username, data in face_vectors_db.items():
                if data["method"] == "deep_learning":
                    reg_enc = np.array(data["embedding"])
                    # Calculate Cosine Similarity (higher is better)
                    similarity = np.dot(reg_enc, unknown_enc) / (np.linalg.norm(reg_enc) * np.linalg.norm(unknown_enc))
                    if similarity > highest_similarity:
                        highest_similarity = similarity
                        best_match_username = username
            
            # Strict Threshold: similarity must be greater than 0.85 (85%)
            if best_match_username and highest_similarity >= 0.85:
                return {
                    "status": "success",
                    "username": best_match_username,
                    "similarity": round(float(highest_similarity), 2)
                }

    # Fallback/Histogram-based math match matching
    (x, y, w, h) = faces[0]
    face_roi = gray[y:y+h, x:x+w]
    resized_roi = cv2.resize(face_roi, (64, 64)).flatten()

    for username, data in face_vectors_db.items():
        if data["method"] == "histogram":
            reg_feat = np.array(data["embedding"])
            # Normalize correlation correlation score
            res = cv2.matchTemplate(resized_roi.astype(np.float32), reg_feat.astype(np.float32), cv2.TM_CCOEFF_NORMED)
            score = res[0][0]
            if score > highest_similarity:
                highest_similarity = score
                best_match_username = username

    # Threshold correlation score >= 0.70 (70% matching rate)
    if best_match_username and highest_similarity >= 0.70:
        return {
            "status": "success",
            "username": best_match_username,
            "similarity": round(float(highest_similarity), 2)
        }

    raise HTTPException(status_code=401, detail="Ruxsat berilmadi: Yuz mos kelmadi yoki o'xshashlik darajasi juda past!")
