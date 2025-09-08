# backend/open_webui/routers/tableau.py
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
import os, time, requests, jwt  # pip: pyjwt[crypto]
from typing import Optional

router = APIRouter()

# ── ENV 읽기 ─────────────────────────────────────────────
TABLEAU_HOST = os.getenv("TABLEAU_HOST")                 # 예: https://tableau.example.com
TABLEAU_SITE = os.getenv("TABLEAU_SITE", "")             # 기본 사이트면 ''(빈 문자열)

# Connected Apps (JWT 임베딩)
TABLEAU_CONNECTED_APP_CLIENT_ID = os.getenv("TABLEAU_CONNECTED_APP_CLIENT_ID")
TABLEAU_CONNECTED_APP_SECRET_ID = os.getenv("TABLEAU_CONNECTED_APP_SECRET_ID")  # kid
TABLEAU_CONNECTED_APP_SECRET = os.getenv("TABLEAU_CONNECTED_APP_SECRET")        # RS256 private key PEM

# REST API (PAT)
TABLEAU_PAT_NAME = os.getenv("TABLEAU_PAT_NAME")
TABLEAU_PAT_SECRET = os.getenv("TABLEAU_PAT_SECRET")

# ── 간단 헬스체크 ────────────────────────────────────────
@router.get("/tableau/health")
def health():
    if not TABLEAU_HOST:
        raise HTTPException(500, "TABLEAU_HOST not set")
    return {"ok": True, "host": TABLEAU_HOST, "site": TABLEAU_SITE}

# ── JWT 발급(임베딩용) ───────────────────────────────────
@router.post("/tableau/embed-token")
def issue_embed_token(user: Optional[str] = None):
    if not all([TABLEAU_CONNECTED_APP_CLIENT_ID, TABLEAU_CONNECTED_APP_SECRET_ID, TABLEAU_CONNECTED_APP_SECRET]):
        raise HTTPException(500, "Connected Apps env not set")

    now = int(time.time())
    payload = {
        "iss": TABLEAU_CONNECTED_APP_CLIENT_ID,
        "sub": user or "webui-user",
        "aud": "tableau",
        "jti": f"{now}",
        "iat": now,
        "exp": now + 600,  # 10분
        "scp": ["tableau:views:embed"],  # 필요 권한만
        # "resource": {"id": "<view/workbook id>"}  # 필요 시 스코프 더 좁히기
    }
    headers = {"kid": TABLEAU_CONNECTED_APP_SECRET_ID}
    token = jwt.encode(payload, TABLEAU_CONNECTED_APP_SECRET, algorithm="RS256", headers=headers)
    return {"token": token}

# ── REST API 샘플(PAT) ───────────────────────────────────
@router.get("/tableau/rest/me")
def rest_me():
    if not all([TABLEAU_HOST, TABLEAU_PAT_NAME, TABLEAU_PAT_SECRET]):
        raise HTTPException(500, "PAT env not set")

    v = "3.20"  # 서버 버전에 맞게 수정
    signin_url = f"{TABLEAU_HOST}/api/{v}/auth/signin"
    body = {
        "credentials": {
            "personalAccessTokenName": TABLEAU_PAT_NAME,
            "personalAccessTokenSecret": TABLEAU_PAT_SECRET,
            "site": {"contentUrl": TABLEAU_SITE or ""}
        }
    }
    r = requests.post(signin_url, json=body)
    if r.status_code != 200:
        raise HTTPException(r.status_code, f"Signin failed: {r.text}")

    token = r.json()["credentials"]["token"]
    site_id = r.json()["credentials"]["site"]["id"]

    me = requests.get(
        f"{TABLEAU_HOST}/api/{v}/sites/{site_id}/users/current",
        headers={"X-Tableau-Auth": token}
    )
    return JSONResponse(me.json())
