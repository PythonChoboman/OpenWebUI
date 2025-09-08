# 맨 위에 필요하다면 import 추가
import os
import requests
import mimetypes

BASE_URL = os.environ.get("OPENWEBUI_URL", "http://localhost:3000")
API_KEY  = os.environ.get("OPENWEBUI_API_KEY")

def upload_to_kb(kb_id: str, file_path: str):
    """
    Open WebUI 지식기반에 파일 업로드 (정식 업로드 엔드포인트 사용)
    """
    url = f"{BASE_URL}/api/v1/knowledge/upload"
    headers = {"Authorization": f"Bearer {API_KEY}"}

    mime = mimetypes.guess_type(file_path)[0] or "application/octet-stream"
    with open(file_path, "rb") as f:
        files = {"file": (os.path.basename(file_path), f, mime)}
        data = {"knowledge_id": kb_id}
        r = requests.post(url, headers=headers, files=files, data=data, timeout=120)
    r.raise_for_status()
    return r.json()
