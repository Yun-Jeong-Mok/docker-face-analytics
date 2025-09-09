# shared/app/main.py

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from sklearn.metrics.pairwise import cosine_similarity
import chromadb
import requests
import base64
import os
import uuid
import numpy as np

# FastAPI 앱 생성
app = FastAPI()

# --- 환경 변수 로드 ---
SERVER_ROLE = os.getenv('SERVER_ROLE', 'unknown')
AI_SERVER_URL = os.getenv("AI_SERVER_URL") # AI 서버 주소
CHROMA_SERVER_HOST = os.getenv("CHROMA_SERVER_HOST", "chromadb")
CHROMA_SERVER_PORT = int(os.getenv("CHROMA_SERVER_PORT", "8888")) # 변경된 포트 반영

# --- ChromaDB 초기화 ---
client = chromadb.HttpClient(host=CHROMA_SERVER_HOST, port=CHROMA_SERVER_PORT)
collection = client.get_or_create_collection(name="face_embeddings")

# --- AI 서버와 통신하는 헬퍼 함수 ---
async def get_embedding_from_ai_server(image_bytes: bytes):
    if not AI_SERVER_URL:
        raise HTTPException(status_code=500, detail="AI_SERVER_URL이 설정되지 않았습니다.")
    
    image_base64 = base64.b64encode(image_bytes).decode("utf-8")
    payload = {"image_base64": image_base64}
    
    try:
        response = requests.post(f"{AI_SERVER_URL}/embedding", json=payload, timeout=20)
        response.raise_for_status()
        result = response.json()
        if "error" in result:
            raise HTTPException(status_code=400, detail=result['error'])
        return result.get("embedding")
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=503, detail=f"AI 서버에 연결할 수 없습니다: {e}")

# DB 검색 
def find_best_match(query_embedding):
    if collection.count() == 0:
        return None, -1
        
    results = collection.get(include=["embeddings"])
    db_embeddings = np.array(results['embeddings'])
    db_ids = results['ids']

    similarities = cosine_similarity([query_embedding], db_embeddings)[0]
    
    best_match_index = np.argmax(similarities)
    max_sim = similarities[best_match_index]
    best_id = db_ids[best_match_index]
    
    return best_id, float(max_sim)

# 엔드포인트

@app.post("/register")
async def register_face(file: UploadFile = File(...), name: str = "unknown"):
    try:
        image_bytes = await file.read()
        embedding = await get_embedding_from_ai_server(image_bytes)
        
        face_id = str(uuid.uuid4())
        
        collection.add(
            embeddings=[embedding],
            documents=[f"Face of {name}"],
            metadatas=[{"name": name, "registered_by": SERVER_ROLE}],
            ids=[face_id]
        )
        
        return {"status": "success", "message": f"얼굴이 등록되었습니다: {name}", "face_id": face_id, "server": SERVER_ROLE}
    except HTTPException as e:
        return JSONResponse(status_code=e.status_code, content={"message": e.detail})
    except Exception as e:
        return JSONResponse(status_code=500, content={"message": str(e)})

@app.post("/verify")
async def verify_face(file: UploadFile = File(...)):
    try:
        image_bytes = await file.read()
        embedding = await get_embedding_from_ai_server(image_bytes)
        
        match_id, similarity = find_best_match(embedding)

        if similarity > 0.7: # 임계값은 임의로 조정
            return {"인증": "성공", "ID": match_id, "유사도": similarity, "server": SERVER_ROLE}
        else:
            return {"인증": "실패", "유사도": similarity, "server": SERVER_ROLE}
    except HTTPException as e:
        return JSONResponse(status_code=e.status_code, content={"message": e.detail})
    except Exception as e:
        return JSONResponse(status_code=500, content={"message": str(e)})

# 상태 확인용 엔드포인트들 
@app.get("/health")
async def health_check():
    return {"status": "ok", "server": SERVER_ROLE}

@app.get("/db/status")
async def db_status():
    try:
        count = collection.count()
        return {"status": "ok", "total_faces": count, "server": SERVER_ROLE}
    except Exception as e:
        return JSONResponse(status_code=500, content={"message": str(e)})

@app.get("/db/list")
def get_face_list():
    results = collection.get(include=["embeddings", "metadatas", "documents"])
    
    faces = []
    for i in range(len(results['ids'])):
        embedding = results['embeddings'][i]
        if hasattr(embedding, "tolist"):
            embedding = embedding.tolist()
        faces.append({
            "id": results['ids'][i],
            "embedding": embedding,
            "metadata": results['metadatas'][i],
            "document": results['documents'][i]
        })
    return {"faces": faces, "server": "main"}
