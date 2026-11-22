import os
import json
import time
import shutil
import tempfile
import logging
from contextlib import asynccontextmanager
from typing import Dict, Any, Optional

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, UploadFile, File, Form, HTTPException, Response
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from client.config import SERVER_HOST, SERVER_PORT, BASE_DIR
from client.core.telegram_engine import telegram_engine
from client.security.phishing_shield import scan_text_heuristics, scan_with_gemini_ai
from client.security.deepfake_detector import convert_audio_for_gemini, analyze_audio_deepfake_ai

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("kiberiz_client_server")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: initialize telethon engine
    try:
        await telegram_engine.initialize()
    except Exception as e:
        logger.error(f"Engine startup error: {e}")
    yield
    # Shutdown
    if telegram_engine.client and telegram_engine.client.is_connected():
        await telegram_engine.client.disconnect()

app = FastAPI(title="KiberIz Cyber-Shield Telegram Client", lifespan=lifespan)

@app.middleware("http")
async def add_security_headers(request, call_next):
    response = await call_next(request)
    response.headers["Service-Worker-Allowed"] = "/"
    return response

# Mount static files if present
static_dir = BASE_DIR / "static"
static_dir.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Models
class PhoneLoginRequest(BaseModel):
    phone: str

class CodeLoginRequest(BaseModel):
    code: str

class Password2FARequest(BaseModel):
    password: str

class SendMessageRequest(BaseModel):
    text: str

class TextScanRequest(BaseModel):
    text: str
    deep_ai: bool = False

class ProfileUpdateRequest(BaseModel):
    first_name: str
    last_name: Optional[str] = ""
    about: Optional[str] = ""

@app.get("/favicon.ico", include_in_schema=False)
@app.get("/favicon.svg", include_in_schema=False)
async def favicon():
    icon_path = BASE_DIR / "static" / "favicon.ico"
    if icon_path.exists():
        return FileResponse(icon_path, media_type="image/x-icon")
    svg_path = BASE_DIR / "static" / "favicon.svg"
    if svg_path.exists():
        return FileResponse(svg_path, media_type="image/svg+xml")
    return Response(content="", media_type="image/x-icon", status_code=204)

@app.get("/custom", response_class=HTMLResponse)
async def serve_custom_index():
    template_path = BASE_DIR / "templates" / "index.html"
    if template_path.exists():
        with open(template_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse("<h1>KiberIz Custom UI yuklanmoqda...</h1>")

@app.get("/api/auth/status")
async def get_auth_status():
    return await telegram_engine.get_auth_state()

@app.post("/api/auth/send-code")
async def send_code(req: PhoneLoginRequest):
    res = await telegram_engine.send_login_code(req.phone)
    return res

@app.post("/api/auth/submit-code")
async def submit_code(req: CodeLoginRequest):
    res = await telegram_engine.submit_login_code(req.code)
    return res

@app.post("/api/auth/submit-2fa")
async def submit_2fa(req: Password2FARequest):
    res = await telegram_engine.submit_2fa_password(req.password)
    return res

@app.get("/api/auth/qr")
async def get_qr_login():
    res = await telegram_engine.get_qr_login_data()
    return res

@app.get("/api/auth/qr-status")
async def get_qr_status():
    return await telegram_engine.check_qr_login_status()

@app.post("/api/auth/logout")
async def logout():
    return await telegram_engine.logout()

@app.get("/api/account/security-audit")
async def security_audit():
    res = await telegram_engine.run_security_audit()
    return res

@app.get("/api/threats/recent")
async def get_recent_threats():
    return {"threats": list(telegram_engine.recent_threats)}

@app.get("/api/dialogs")
async def get_dialogs():
    dialogs = await telegram_engine.get_dialogs_list(limit=35)
    return {"dialogs": dialogs}

async def _resolve_chat_id(chat_id: str) -> Any:
    if str(chat_id).lower() == "me":
        return "me"
    try:
        return int(chat_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Noto'g'ri chat ID formati")

@app.get("/api/messages/{chat_id}")
async def get_chat_messages(chat_id: str):
    cid = await _resolve_chat_id(chat_id)
    messages = await telegram_engine.get_chat_messages(cid, limit=40)
    return {"messages": messages}

@app.get("/api/media/{chat_id}/{message_id}")
async def get_chat_media(chat_id: str, message_id: int):
    cid = await _resolve_chat_id(chat_id)
    res = await telegram_engine.get_media(cid, message_id)
    if not res:
        raise HTTPException(status_code=404, detail="Media topilmadi yoki yuklab bo'lmadi")
    media_bytes, mime_type = res
    return Response(content=media_bytes, media_type=mime_type)

@app.get("/api/avatar/{entity_id}")
async def get_avatar_endpoint(entity_id: str):
    cid = await _resolve_chat_id(entity_id)
    res = await telegram_engine.get_avatar(cid)
    if not res:
        raise HTTPException(status_code=404, detail="Avatar mavjud emas")
    data_bytes, mime = res
    return Response(content=data_bytes, media_type=mime, headers={"Cache-Control": "public, max-age=86400"})

@app.post("/api/chat/active-scan/{chat_id}")
async def scan_active_chat(chat_id: str):
    cid = await _resolve_chat_id(chat_id)
    return await telegram_engine.audit_active_chat(cid)

@app.post("/api/messages/{chat_id}/send")
async def send_chat_message(chat_id: str, req: SendMessageRequest):
    cid = await _resolve_chat_id(chat_id)
    res = await telegram_engine.send_chat_message(cid, req.text)
    return res

@app.post("/api/scan/text")
async def scan_custom_text(req: TextScanRequest):
    if req.deep_ai:
        res = await scan_with_gemini_ai(req.text)
    else:
        res = scan_text_heuristics(req.text)
    return res

@app.post("/api/scan/audio")
async def scan_audio(file: UploadFile = File(...)):
    suffix = os.path.splitext(file.filename)[1] or ".ogg"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp_file:
        shutil.copyfileobj(file.file, tmp_file)
        tmp_path = tmp_file.name

    try:
        mp3_bytes = convert_audio_for_gemini(tmp_path)
        res = await analyze_audio_deepfake_ai(mp3_bytes, mime_type="audio/mp3")
        return res
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

@app.get("/api/profile/full")
async def get_profile_full():
    return await telegram_engine.get_full_user_profile()

@app.post("/api/profile/update")
async def update_profile(req: ProfileUpdateRequest):
    return await telegram_engine.update_profile(req.first_name, req.last_name, req.about)

@app.post("/api/profile/photo")
async def update_profile_photo(file: UploadFile = File(...)):
    suffix = os.path.splitext(file.filename)[1] or ".jpg"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp_file:
        shutil.copyfileobj(file.file, tmp_file)
        tmp_path = tmp_file.name
    try:
        res = await telegram_engine.update_profile_photo(tmp_path)
        return res
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

@app.get("/api/storage/info")
async def get_storage_info():
    return telegram_engine.get_storage_stats()

@app.post("/api/storage/clear-cache")
async def clear_storage_cache():
    return telegram_engine.clear_cache()

class WallpaperConfigRequest(BaseModel):
    type: str = "preset"
    presetKey: str = "telegram_doodle_dark"
    customUrl: Optional[str] = None
    fit: str = "cover"
    dim: int = 40
    blur: int = 0

WALLPAPER_CONFIG_PATH = os.path.join(BASE_DIR, "data", "wallpaper_config.json")
CUSTOM_WALLPAPER_PATH = os.path.join(BASE_DIR, "data", "custom_wallpaper.jpg")

@app.get("/api/wallpaper")
async def get_wallpaper():
    if os.path.exists(WALLPAPER_CONFIG_PATH):
        try:
            with open(WALLPAPER_CONFIG_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "type": "preset",
        "presetKey": "telegram_doodle_dark",
        "customUrl": None,
        "fit": "cover",
        "dim": 40,
        "blur": 0
    }

@app.post("/api/wallpaper")
async def save_wallpaper(cfg: WallpaperConfigRequest):
    data_dir = os.path.join(BASE_DIR, "data")
    os.makedirs(data_dir, exist_ok=True)
    cfg_dict = cfg.model_dump()
    with open(WALLPAPER_CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg_dict, f, indent=2)
    return {"status": "ok", "config": cfg_dict}

@app.post("/api/wallpaper/upload")
async def upload_wallpaper_file(file: UploadFile = File(...)):
    data_dir = os.path.join(BASE_DIR, "data")
    os.makedirs(data_dir, exist_ok=True)
    with open(CUSTOM_WALLPAPER_PATH, "wb") as f:
        shutil.copyfileobj(file.file, f)
    return {"status": "ok", "url": f"/api/wallpaper/file?v={int(time.time())}"}

@app.get("/api/wallpaper/file")
async def get_custom_wallpaper_file():
    if os.path.exists(CUSTOM_WALLPAPER_PATH):
        return FileResponse(CUSTOM_WALLPAPER_PATH)
    raise HTTPException(status_code=404, detail="No custom wallpaper uploaded")

@app.websocket("/ws/live-shield")
async def websocket_live_shield(websocket: WebSocket):
    await websocket.accept()
    telegram_engine.websocket_listeners.add(websocket)
    try:
        while True:
            # Keep-alive ping / pong
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        telegram_engine.websocket_listeners.discard(websocket)
    except Exception:
        telegram_engine.websocket_listeners.discard(websocket)

@app.get("/card", response_class=HTMLResponse)
@app.get("/card/{username}", response_class=HTMLResponse)
async def serve_3d_card(username: Optional[str] = None):
    template_path = BASE_DIR / "templates" / "card.html"
    if template_path.exists():
        with open(template_path, "r", encoding="utf-8") as f:
            html = f.read()
        if username:
            clean_name = username.replace("@", "").strip().upper()
            html = html.replace("PAVEL DUROV", clean_name)
        return HTMLResponse(content=html)
    return HTMLResponse("<h1>3D Card yuklanmoqda...</h1>")

# Mount Telegram Web A client files at root / and /web_a
web_a_dir = BASE_DIR / "web_a"
if web_a_dir.exists():
    app.mount("/web_a", StaticFiles(directory=str(web_a_dir), html=True), name="web_a_sub")
    app.mount("/", StaticFiles(directory=str(web_a_dir), html=True), name="web_a")
