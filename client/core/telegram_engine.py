import asyncio
import io
import base64
import logging
from pathlib import Path
from collections import deque
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
import qrcode
from PIL import Image
import httpx
from telethon import TelegramClient, events
from telethon.errors import (
    SessionPasswordNeededError,
    PhoneCodeInvalidError,
    PasswordHashInvalidError,
    PhoneNumberInvalidError,
    FloodWaitError
)
from telethon.tl.functions.account import GetAuthorizationsRequest, GetPrivacyRequest
from telethon.tl.types import (
    InputPrivacyKeyPhoneNumber,
    InputPrivacyKeyStatusTimestamp,
    PrivacyValueAllowAll,
    PrivacyValueAllowContacts,
    PrivacyValueDisallowAll
)
from client.config import API_ID, API_HASH, SESSION_FILE, MEDIA_CACHE_DIR, DATA_DIR, GEMINI_KEYS, GEMINI_MODELS
from client.security.phishing_shield import scan_text_heuristics, scan_with_gemini_ai

logger = logging.getLogger("telegram_engine")

class TelegramEngine:
    def __init__(self):
        self.api_id = API_ID
        self.api_hash = API_HASH
        self.session_file = SESSION_FILE
        self.client: Optional[TelegramClient] = None
        self._phone: Optional[str] = None
        self._phone_code_hash: Optional[str] = None
        self._qr_login = None
        self.recent_threats = deque(maxlen=100)
        self.websocket_listeners = set()
        self._dialog_entities: Dict[int, Any] = {}
        self._current_user = None
        self._loop = None
        self._is_started = False

    async def initialize(self):
        """Initializes the Telethon client instance and registers event listeners."""
        if self._is_started and self.client:
            return

        self._loop = asyncio.get_running_loop()
        self.client = TelegramClient(self.session_file, self.api_id, self.api_hash)
        await self.client.connect()
        self._is_started = True

        # Register live Cyber-Shield listener
        @self.client.on(events.NewMessage)
        async def shield_message_listener(event):
            try:
                text = event.raw_text
                if not text:
                    return

                # Fast heuristic scan
                analysis = scan_text_heuristics(text)
                if analysis.get("risk_score", 0) >= 25:
                    sender = await event.get_sender()
                    chat = await event.get_chat()
                    
                    sender_name = getattr(sender, "first_name", "") or getattr(chat, "title", "Noma'lum")
                    chat_title = getattr(chat, "title", sender_name)

                    threat_record = {
                        "id": f"th_{int(datetime.now().timestamp()*1000)}",
                        "timestamp": datetime.now().strftime("%H:%M:%S %d.%m.%Y"),
                        "chat_id": event.chat_id,
                        "chat_title": chat_title,
                        "sender_name": sender_name,
                        "text_snippet": text[:160] + ("..." if len(text) > 160 else ""),
                        "risk_level": analysis.get("risk_level", "SUSPICIOUS"),
                        "risk_score": analysis.get("risk_score", 0),
                        "flags": analysis.get("flags", []),
                        "categories": analysis.get("categories", []),
                        "urls": analysis.get("urls", [])
                    }
                    self.recent_threats.appendleft(threat_record)
                    await self.broadcast_threat(threat_record)
            except Exception as e:
                logger.error(f"Live shield listener error: {e}")

        logger.info("TelegramEngine initialized and connected.")

    async def broadcast_threat(self, threat: Dict[str, Any]):
        """Dispatches detected live threat to all active WebSocket clients."""
        dead_ws = set()
        for ws in self.websocket_listeners:
            try:
                await ws.send_json({"type": "THREAT_ALERT", "data": threat})
            except Exception:
                dead_ws.add(ws)
        self.websocket_listeners -= dead_ws

    async def get_auth_state(self) -> Dict[str, Any]:
        """Returns the current connection and login status of the client."""
        if not self.client or not self.client.is_connected():
            return {"status": "DISCONNECTED", "is_authorized": False}

        is_auth = await self.client.is_user_authorized()
        if is_auth:
            me = await self.client.get_me()
            self._current_user = me
            has_photo = bool(getattr(me, "photo", None))
            return {
                "status": "AUTHENTICATED",
                "is_authorized": True,
                "user": {
                    "id": me.id,
                    "first_name": me.first_name,
                    "last_name": me.last_name or "",
                    "username": me.username or "",
                    "phone": me.phone or "",
                    "is_bot": me.bot,
                    "has_photo": has_photo,
                    "avatar_url": f"/api/avatar/{me.id}" if has_photo else None
                }
            }

        if self._phone and self._phone_code_hash:
            return {"status": "AWAITING_CODE", "phone": self._phone, "is_authorized": False}

        return {"status": "UNAUTHENTICATED", "is_authorized": False}

    async def send_login_code(self, phone: str) -> Dict[str, Any]:
        """Sends a verification code request to Telegram."""
        await self.initialize()
        phone = phone.strip().replace(" ", "").replace("-", "")
        if not phone.startswith("+"):
            phone = "+" + phone

        try:
            req = await self.client.send_code_request(phone)
            self._phone = phone
            self._phone_code_hash = req.phone_code_hash
            return {
                "success": True,
                "message": f"{phone} raqamiga Telegram tasdiqlash kodi yuborildi.",
                "phone": phone
            }
        except PhoneNumberInvalidError:
            return {"success": False, "error": "Telefon raqami noto'g'ri kiritildi."}
        except FloodWaitError as e:
            return {"success": False, "error": f"Telegram cheklovi (FloodWait): Iltimos, {e.seconds} soniya kuting."}
        except Exception as e:
            return {"success": False, "error": f"Xatolik: {str(e)}"}

    async def submit_login_code(self, code: str) -> Dict[str, Any]:
        """Submits the SMS/Telegram code to authenticate."""
        if not self._phone or not self._phone_code_hash:
            return {"success": False, "error": "Avval telefon raqamiga kod so'rang."}

        try:
            user = await self.client.sign_in(self._phone, code.strip(), phone_code_hash=self._phone_code_hash)
            return {
                "success": True,
                "status": "AUTHENTICATED",
                "user": {
                    "id": user.id,
                    "first_name": user.first_name,
                    "username": user.username or ""
                }
            }
        except SessionPasswordNeededError:
            return {
                "success": True,
                "status": "AWAITING_PASSWORD",
                "message": "Akkauntingizda Ikki bosqichli autentifikatsiya (2FA) yoqilgan. Parolni kiriting."
            }
        except PhoneCodeInvalidError:
            return {"success": False, "error": "Kiritilgan tasdiqlash kodi noto'g'ri!"}
        except Exception as e:
            return {"success": False, "error": f"Kirishda xatolik: {str(e)}"}

    async def submit_2fa_password(self, password: str) -> Dict[str, Any]:
        """Submits 2FA password to complete sign in."""
        try:
            user = await self.client.sign_in(password=password.strip())
            return {
                "success": True,
                "status": "AUTHENTICATED",
                "user": {
                    "id": user.id,
                    "first_name": user.first_name,
                    "username": user.username or ""
                }
            }
        except PasswordHashInvalidError:
            return {"success": False, "error": "2FA paroli noto'g'ri!"}
        except Exception as e:
            return {"success": False, "error": f"2FA xatosi: {str(e)}"}

    async def get_qr_login_data(self) -> Dict[str, Any]:
        """Generates a QR code for instant mobile Telegram scanning login."""
        await self.initialize()
        try:
            self._qr_login = await self.client.qr_login()
            url = self._qr_login.url

            # Render QR code image to base64 with center KiberIz logo
            qr = qrcode.QRCode(box_size=8, border=2, error_correction=qrcode.constants.ERROR_CORRECT_H)
            qr.add_data(url)
            qr.make(fit=True)
            img = qr.make_image(fill_color="#00f0dc", back_color="#070d1e").convert("RGBA")

            # Center KiberIz Cyber-Shield Logo
            logo_path = Path(__file__).resolve().parent.parent / "static" / "kiberiz_logo.png"
            if logo_path.exists():
                try:
                    logo = Image.open(str(logo_path)).convert("RGBA")
                    qr_w, qr_h = img.size
                    logo_size = int(qr_w * 0.26)
                    logo = logo.resize((logo_size, logo_size), Image.Resampling.LANCZOS)
                    pos = ((qr_w - logo_size) // 2, (qr_h - logo_size) // 2)
                    img.paste(logo, pos, mask=logo)
                except Exception as logo_err:
                    logger.warning(f"Failed to overlay KiberIz logo on QR: {logo_err}")

            buf = io.BytesIO()
            img.save(buf, format="PNG")
            b64_qr = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("utf-8")

            return {
                "success": True,
                "qr_image": b64_qr,
                "login_url": url,
                "expires": self._qr_login.expires.isoformat() if hasattr(self._qr_login, "expires") else None
            }
        except Exception as e:
            return {"success": False, "error": f"QR kod yaratishda xatolik: {str(e)}"}

    async def check_qr_login_status(self) -> Dict[str, Any]:
        """Checks if the user scanned the QR code."""
        if not self._qr_login:
            return {"success": False, "authorized": False}
        try:
            user = await self._qr_login.wait(timeout=2)
            return {
                "success": True,
                "authorized": True,
                "user": {
                    "id": user.id,
                    "first_name": user.first_name,
                    "username": user.username or ""
                }
            }
        except SessionPasswordNeededError:
            return {"success": True, "authorized": False, "needs_password": True}
        except asyncio.TimeoutError:
            return {"success": True, "authorized": False}
        except Exception as e:
            return {"success": False, "authorized": False, "error": str(e)}

    async def logout(self) -> Dict[str, Any]:
        """Logs out and clears session."""
        if self.client:
            if await self.client.is_user_authorized():
                await self.client.log_out()
            await self.client.disconnect()
        self._phone = None
        self._phone_code_hash = None
        self._is_started = False
        return {"success": True, "message": "Akkauntdan muvaffaqiyatli chiqildi."}

    async def run_security_audit(self) -> Dict[str, Any]:
        """Comprehensive cybersecurity audit of the connected Telegram account."""
        if not self.client or not await self.client.is_user_authorized():
            return {"success": False, "error": "Avval Telegram akkauntingizga kiring."}

        score = 100
        vulnerabilities = []
        recommendations = []
        sessions_info = []

        try:
            # 1. Active Authorizations / Sessions
            auths = await self.client(GetAuthorizationsRequest())
            for a in auths.authorizations:
                s_dict = {
                    "hash": a.hash,
                    "device_model": a.device_model,
                    "platform": a.platform,
                    "system_version": a.system_version,
                    "ip": a.ip,
                    "country": a.country,
                    "region": a.region,
                    "date_active": a.date_active.strftime("%d.%m.%Y %H:%M") if a.date_active else "Noma'lum",
                    "is_current": a.current
                }
                sessions_info.append(s_dict)

            if len(sessions_info) > 4:
                score -= 15
                vulnerabilities.append(f"Akkauntga {len(sessions_info)} ta turli qurilma ulangan. Eski sessiyalar xavf tug'dirishi mumkin.")
                recommendations.append("Foydalanilmayotgan eski qurilma sessiyalarini 'Sozlamalar -> Qurilmalar' orqali o'chirib tashlang.")

            # 2. Check Privacy Settings (Phone Number)
            try:
                phone_privacy = await self.client(GetPrivacyRequest(InputPrivacyKeyPhoneNumber()))
                is_phone_public = any(isinstance(r, PrivacyValueAllowAll) for r in phone_privacy.rules)
                if is_phone_public:
                    score -= 25
                    vulnerabilities.append("Telefon raqamingiz HAMMAGA (Public) ochiq ko'rinmoqda! Bu profilingizni osonlikcha topish va fishing nishoni qilishga imkon beradi.")
                    recommendations.append("Telefon raqam ko'rinishini 'Faqat kontaktlar' (My Contacts) yoki 'Hech kim' (Nobody) ga o'zgartiring.")
            except Exception as e:
                logger.warning(f"Phone privacy check warning: {e}")

            # 3. Check Privacy Settings (Last Seen)
            try:
                last_seen_privacy = await self.client(GetPrivacyRequest(InputPrivacyKeyStatusTimestamp()))
                is_last_seen_public = any(isinstance(r, PrivacyValueAllowAll) for r in last_seen_privacy.rules)
                if is_last_seen_public:
                    score -= 10
                    vulnerabilities.append("Oxirgi faollik vaqtingiz (Last Seen) barcha foydalanuvchilarga ko'rinmoqda. Bu orqali qachon uxlayotganingiz yoki bo'sh vaqtingizni tahlil qilish mumkin.")
                    recommendations.append("So'nggi faollikni 'Faqat kontaktlarim'ga cheklang.")
            except Exception as e:
                logger.warning(f"Last seen privacy check warning: {e}")

        except Exception as e:
            logger.error(f"Security audit execution error: {e}")

        score = max(score, 20)

        if score >= 85:
            grade = "A (A'lo)"
            level = "Xavfsiz va himoyalangan"
        elif score >= 65:
            grade = "B (Yaxshi)"
            level = "O'rtacha himoya (kuchaytirish tavsiya etiladi)"
        else:
            grade = "C (Xavfli)"
            level = "Yuqori xavf mavjud! Kiber-gigiyena qoidalariga rioya qiling"

        return {
            "success": True,
            "security_score": score,
            "grade": grade,
            "level": level,
            "total_sessions": len(sessions_info),
            "sessions": sessions_info,
            "vulnerabilities": vulnerabilities,
            "recommendations": recommendations,
            "audit_time": datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        }

    async def get_dialogs_list(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Returns recent dialogs with unread counts, security status, precise categories and avatar URLs."""
        if not self.client or not await self.client.is_user_authorized():
            return []

        dialogs = await self.client.get_dialogs(limit=limit)
        results = []
        for d in dialogs:
            self._dialog_entities[d.id] = d.entity
            preview = d.message.message if d.message and d.message.message else "[Media/Fayl]"
            analysis = scan_text_heuristics(preview)

            is_user = d.is_user
            is_bot = False
            is_group = False
            is_channel = False

            if is_user:
                is_bot = bool(getattr(d.entity, "bot", False))
                if is_bot:
                    category = "bots"
                else:
                    category = "personal"
            elif d.is_channel:
                is_megagroup = bool(getattr(d.entity, "megagroup", False) or getattr(d.entity, "gigagroup", False) or d.is_group)
                if is_megagroup:
                    is_group = True
                    category = "groups"
                else:
                    is_channel = True
                    category = "channels"
            elif d.is_group:
                is_group = True
                category = "groups"
            else:
                category = "other"

            has_avatar = bool(getattr(d.entity, "photo", None))
            avatar_url = f"/api/avatar/{d.id}" if has_avatar else None

            results.append({
                "id": d.id,
                "title": d.title or "Noma'lum Chat",
                "unread_count": d.unread_count,
                "is_user": is_user,
                "is_bot": is_bot,
                "is_group": is_group,
                "is_channel": is_channel,
                "category": category,
                "has_avatar": has_avatar,
                "avatar_url": avatar_url,
                "date": d.date.strftime("%H:%M") if d.date else "",
                "preview": preview[:60],
                "security_flag": analysis.get("risk_level", "SAFE")
            })

        # Pre-cache avatars in background for ultra-fast loading
        try:
            asyncio.create_task(self._prefetch_avatars(dialogs))
        except Exception:
            pass

        return results

    async def _prefetch_avatars(self, dialogs):
        """Asynchronously pre-caches avatar photos in background."""
        MEDIA_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        for d in dialogs:
            try:
                cache_file = MEDIA_CACHE_DIR / f"avatar_{d.id}.jpg"
                if not cache_file.exists() and getattr(d.entity, "photo", None):
                    await self.client.download_profile_photo(d.entity, file=str(cache_file), download_big=False)
            except Exception:
                pass

    async def get_avatar(self, entity_id: int) -> Optional[Tuple[bytes, str]]:
        """Fetches and caches profile avatar for a user, group, or channel."""
        if not self.client or not await self.client.is_user_authorized():
            return None

        MEDIA_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        cache_file = MEDIA_CACHE_DIR / f"avatar_{entity_id}.jpg"

        if cache_file.exists() and cache_file.stat().st_size > 0:
            try:
                return cache_file.read_bytes(), "image/jpeg"
            except Exception:
                pass

        try:
            if entity_id == 0 or (self._current_user and entity_id == self._current_user.id):
                entity = await self.client.get_me()
            elif entity_id in self._dialog_entities:
                entity = self._dialog_entities[entity_id]
            else:
                entity = await self.client.get_entity(entity_id)

            if not getattr(entity, "photo", None):
                return None

            path = await self.client.download_profile_photo(entity, file=str(cache_file), download_big=False)
            if path and cache_file.exists() and cache_file.stat().st_size > 0:
                return cache_file.read_bytes(), "image/jpeg"
        except Exception as e:
            logger.warning(f"Error downloading avatar for {entity_id}: {e}")
            return None
        return None

    async def get_me(self) -> Optional[Dict[str, Any]]:
        """Returns authorized user basic profile dict."""
        if not self.client or not await self.client.is_user_authorized():
            return None
        me = await self.client.get_me()
        if not me:
            return None
        return {
            "id": me.id,
            "first_name": me.first_name or "",
            "last_name": me.last_name or "",
            "username": me.username or "",
            "phone": me.phone or ""
        }

    async def get_chat_messages(self, chat_id: Any, limit: int = 40) -> List[Dict[str, Any]]:
        """Returns messages in a chat with full media detection (photos, voice, audio) and security scanning."""
        if not self.client or not await self.client.is_user_authorized():
            return []

        target = "me" if str(chat_id).lower() == "me" else int(chat_id)
        messages = await self.client.get_messages(target, limit=limit)
        results = []
        for m in reversed(messages):
            text = m.raw_text or ""
            scan = scan_text_heuristics(text)

            media_type = None
            if m.photo:
                media_type = "photo"
            elif m.voice:
                media_type = "voice"
            elif m.audio:
                media_type = "audio"
            elif m.video:
                is_round = False
                if getattr(m, "video_note", False):
                    is_round = True
                elif m.document and hasattr(m.document, "attributes"):
                    for attr in m.document.attributes:
                        if getattr(attr, "round_message", False):
                            is_round = True
                            break
                media_type = "round_video" if is_round else "video"
            elif m.document and hasattr(m.document, "mime_type"):
                mime = m.document.mime_type
                if mime.startswith("image/"):
                    media_type = "photo"
                elif mime.startswith("audio/"):
                    media_type = "audio"
                elif mime.startswith("video/"):
                    is_round = False
                    if hasattr(m.document, "attributes"):
                        for attr in m.document.attributes:
                            if getattr(attr, "round_message", False):
                                is_round = True
                                break
                    media_type = "round_video" if is_round else "video"
                else:
                    media_type = "document"

            views = getattr(m, "views", None)
            reactions_data = []
            if getattr(m, "reactions", None) and hasattr(m.reactions, "results"):
                for r in m.reactions.results:
                    em = getattr(r.reaction, "emoticon", "") if hasattr(r.reaction, "emoticon") else ""
                    if em:
                        reactions_data.append({"emoji": em, "count": r.count})

            sender_name = None
            if not m.out:
                sender = getattr(m, "sender", None)
                if sender:
                    sender_name = getattr(sender, "first_name", "") or getattr(sender, "title", "")

            results.append({
                "id": m.id,
                "date": m.date.strftime("%H:%M") if m.date else "",
                "date_full": m.date.strftime("%B %d") if m.date else "",
                "sender_id": m.sender_id,
                "sender_name": sender_name,
                "is_outgoing": m.out,
                "text": text,
                "views": views,
                "reactions": reactions_data,
                "has_media": bool(m.media),
                "media_type": media_type,
                "media_url": f"/api/media/{chat_id}/{m.id}" if media_type else None,
                "risk_level": scan.get("risk_level", "SAFE"),
                "risk_score": scan.get("risk_score", 0),
                "flags": scan.get("flags", [])
            })
        return results

    async def get_media(self, chat_id: Any, message_id: int) -> Optional[Tuple[bytes, str]]:
        """Fetches and caches media files (photos, audio, voice notes) for direct display."""
        if not self.client or not await self.client.is_user_authorized():
            return None

        target = "me" if str(chat_id).lower() == "me" else int(chat_id)
        MEDIA_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        cache_file = MEDIA_CACHE_DIR / f"{chat_id}_{message_id}.bin"
        meta_file = MEDIA_CACHE_DIR / f"{chat_id}_{message_id}.meta"

        if cache_file.exists() and meta_file.exists():
            try:
                return cache_file.read_bytes(), meta_file.read_text().strip()
            except Exception:
                pass

        try:
            msg = await self.client.get_messages(target, ids=message_id)
            if not msg or not msg.media:
                return None

            downloaded_path = await asyncio.wait_for(
                self.client.download_media(msg, file=str(cache_file)),
                timeout=18.0
            )
            if not downloaded_path or not cache_file.exists() or cache_file.stat().st_size == 0:
                return None

            mime_type = "image/jpeg"
            if msg.photo:
                mime_type = "image/jpeg"
            elif msg.voice:
                mime_type = "audio/ogg"
            elif msg.audio:
                mime_type = "audio/mp3"
            elif msg.video:
                mime_type = "video/mp4"
            elif msg.document and hasattr(msg.document, "mime_type"):
                mime_type = msg.document.mime_type

            meta_file.write_text(mime_type)
            return cache_file.read_bytes(), mime_type
        except Exception as e:
            logger.error(f"Error downloading media {chat_id}/{message_id}: {e}")
            return None

    async def audit_active_chat(self, chat_id: Any) -> Dict[str, Any]:
        """Real-time automatic AI cybersecurity audit of the currently active chat."""
        if not self.client or not await self.client.is_user_authorized():
            return {"success": False, "error": "Tizimga kirmagansiz."}

        target = "me" if str(chat_id).lower() == "me" else int(chat_id)
        try:
            messages = await self.client.get_messages(target, limit=35)
            texts = []
            all_flags = []
            total_risk = 0
            urls_found = []
            dangerous_message_ids = []

            for m in messages:
                t = m.raw_text or ""
                if t:
                    texts.append(t)
                    scan = scan_text_heuristics(t)
                    if scan["risk_score"] >= 35:
                        dangerous_message_ids.append(m.id)
                        total_risk = max(total_risk, scan["risk_score"])
                        all_flags.extend(scan["flags"])
                        urls_found.extend(scan["urls"])

            all_flags = list(set(all_flags))
            urls_found = list(set(urls_found))

            if total_risk < 20 and not urls_found:
                return {
                    "success": True,
                    "chat_id": chat_id,
                    "risk_level": "SAFE",
                    "risk_score": 0,
                    "blocked_message_ids": [],
                    "blocked_count": 0,
                    "ai_verdict": "Suhbat to'liq xavfsiz holatda. Ochiq kiber-tahdidlar topilmadi.",
                    "flags": [],
                    "urls": [],
                    "recommendation": "Xavfsizlik qoidalariga rioya qilgan holda suhbatni davom ettirishingiz mumkin."
                }

            conversation_snippet = "\n---\n".join(texts[:10])
            prompt = f"""Sen KiberIz-4 faol chat kiber-sentineli (himoyachisi)san.
Foydalanuvchi hozir Telegramda ushbu suhbat ichida turibdi. Suhbatdagi so'nggi xabarlar:
\"\"\"{conversation_snippet}\"\"\"

Aniqlangan havolalar: {', '.join(urls_found) if urls_found else 'Mavjud emas'}
Hevristik xavflar: {', '.join(all_flags) if all_flags else 'Mavjud emas'}

Ushbu chatdagi xavf darajasini tezkor bahola:
- Xavf darajasi: [Xavfsiz / Shubhali / O'ta Xavfli]
- Xavf bahosi: [0-100%]
- Qisqa xulosa (1 jumla):
- Foydalanuvchiga amaliy tavsiya (1 jumla):"""

            for key in GEMINI_KEYS:
                for model in GEMINI_MODELS:
                    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
                    payload = {
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 400}
                    }
                    try:
                        async with httpx.AsyncClient(timeout=10.0) as client:
                            resp = await client.post(url, json=payload)
                            if resp.status_code == 200:
                                data = resp.json()
                                parts = data["candidates"][0]["content"]["parts"]
                                ai_text = "".join(p.get("text", "") for p in parts if "text" in p)
                                
                                level = "DANGEROUS" if total_risk >= 60 else ("SUSPICIOUS" if total_risk >= 20 else "SAFE")
                                return {
                                    "success": True,
                                    "chat_id": chat_id,
                                    "risk_level": level,
                                    "risk_score": total_risk,
                                    "blocked_message_ids": dangerous_message_ids,
                                    "blocked_count": len(dangerous_message_ids),
                                    "ai_verdict": ai_text.splitlines()[0] if ai_text else "Tahlil yakunlandi.",
                                    "ai_report": ai_text,
                                    "flags": all_flags,
                                    "urls": urls_found,
                                    "recommendation": "Shubhali havolalarni ochmang va tasdiqlash kodlarini yubormang."
                                }
                    except Exception as e:
                        logger.warning(f"Active chat Gemini AI call ({model}) failed: {e}")
                        continue

            level = "DANGEROUS" if total_risk >= 60 else ("SUSPICIOUS" if total_risk >= 20 else "SAFE")
            return {
                "success": True,
                "chat_id": chat_id,
                "risk_level": level,
                "risk_score": total_risk,
                "blocked_message_ids": dangerous_message_ids,
                "blocked_count": len(dangerous_message_ids),
                "ai_verdict": f"Suhbatda {len(all_flags)} ta xavfli/shubhali belgi topildi.",
                "flags": all_flags,
                "urls": urls_found,
                "recommendation": "Shubhali havolalarni ochmang va shaxsiy ma'lumotlarni bermang."
            }
        except Exception as e:
            logger.error(f"Active chat audit error: {e}")
            return {"success": False, "error": str(e)}

    async def send_chat_message(self, chat_id: Any, text: str) -> Dict[str, Any]:
        """Sends a message to the specified chat."""
        if not self.client or not await self.client.is_user_authorized():
            return {"success": False, "error": "Tizimga kirmagansiz."}

        target = "me" if str(chat_id).lower() == "me" else int(chat_id)
        try:
            sent = await self.client.send_message(target, text)
            return {"success": True, "message_id": sent.id}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_storage_stats(self) -> Dict[str, Any]:
        """Calculates storage and cache usage."""
        cache_files = [f for f in MEDIA_CACHE_DIR.glob("*") if f.is_file()]
        total_cache_bytes = sum(f.stat().st_size for f in cache_files)
        session_path = Path(f"{self.session_file}.session")
        session_bytes = session_path.stat().st_size if session_path.exists() else 0
        return {
            "cache_files_count": len(cache_files),
            "cache_size_bytes": total_cache_bytes,
            "cache_size_mb": round(total_cache_bytes / (1024 * 1024), 2),
            "session_size_kb": round(session_bytes / 1024, 2),
            "data_dir": str(DATA_DIR)
        }

    def clear_cache(self) -> Dict[str, Any]:
        """Clears media cache folder."""
        cleared_files = 0
        cleared_bytes = 0
        for f in MEDIA_CACHE_DIR.glob("*"):
            if f.is_file():
                try:
                    cleared_bytes += f.stat().st_size
                    f.unlink()
                    cleared_files += 1
                except Exception:
                    pass
        return {
            "success": True,
            "cleared_files": cleared_files,
            "cleared_mb": round(cleared_bytes / (1024 * 1024), 2)
        }

    async def update_profile(self, first_name: str, last_name: str = "", about: str = "") -> Dict[str, Any]:
        """Updates user's first name, last name, and bio."""
        if not self.client or not await self.client.is_user_authorized():
            return {"success": False, "error": "Avval Telegramga kiring"}
        try:
            from telethon.tl.functions.account import UpdateProfileRequest
            await self.client(UpdateProfileRequest(
                first_name=first_name.strip(),
                last_name=last_name.strip() if last_name else "",
                about=about.strip() if about else ""
            ))
            me = await self.client.get_me()
            self._current_user = me
            return {"success": True, "message": "Profil muvaffaqiyatli yangilandi!"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def update_profile_photo(self, file_path: str) -> Dict[str, Any]:
        """Uploads and sets a new profile photo."""
        if not self.client or not await self.client.is_user_authorized():
            return {"success": False, "error": "Avval Telegramga kiring"}
        try:
            file = await self.client.upload_file(file_path)
            from telethon.tl.functions.photos import UploadProfilePhotoRequest
            await self.client(UploadProfilePhotoRequest(file=file))
            # Invalidate cached avatar
            me = await self.client.get_me()
            self._current_user = me
            cache_file = MEDIA_CACHE_DIR / f"avatar_{me.id}.jpg"
            if cache_file.exists():
                cache_file.unlink()
            return {"success": True, "message": "Profil rasmi muvaffaqiyatli o'zgartirildi!"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def get_full_user_profile(self) -> Dict[str, Any]:
        """Fetches full user profile details including bio and stats."""
        if not self.client or not await self.client.is_user_authorized():
            return {"success": False, "error": "Avval Telegramga kiring"}
        try:
            me = await self.client.get_me()
            from telethon.tl.functions.users import GetFullUserRequest
            full_user = await self.client(GetFullUserRequest(me))
            about = getattr(full_user.full_user, "about", "") or ""
            return {
                "success": True,
                "id": me.id,
                "first_name": me.first_name or "",
                "last_name": me.last_name or "",
                "username": me.username or "",
                "phone": me.phone or "",
                "bio": about,
                "has_photo": bool(getattr(me, "photo", None)),
                "avatar_url": f"/api/avatar/{me.id}" if getattr(me, "photo", None) else None
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

# Global Singleton Instance
telegram_engine = TelegramEngine()
