import os
import subprocess
import tempfile
import base64
import httpx
import logging
from typing import Dict, Any
from client.config import GEMINI_KEYS, GEMINI_MODELS

logger = logging.getLogger("deepfake_detector")

def convert_audio_for_gemini(input_path: str) -> bytes:
    """Converts any audio/voice format (ogg, opus, mp4, wav) to 16kHz mono MP3 via ffmpeg."""
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp_out:
        out_path = tmp_out.name

    try:
        cmd = [
            "ffmpeg", "-y", "-i", input_path,
            "-ac", "1",
            "-ar", "16000",
            "-b:a", "64k",
            out_path
        ]
        res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20)
        if res.returncode == 0 and os.path.exists(out_path):
            with open(out_path, "rb") as f:
                return f.read()
    except Exception as e:
        logger.error(f"ffmpeg conversion error: {e}")
    finally:
        if os.path.exists(out_path):
            os.remove(out_path)

    # Fallback: read original
    with open(input_path, "rb") as f:
        return f.read()

async def analyze_audio_deepfake_ai(audio_bytes: bytes, mime_type: str = "audio/mp3") -> Dict[str, Any]:
    """Analyzes audio using Gemini Multimodal Audio to detect synthetic speech / voice cloning."""
    if not GEMINI_KEYS:
        return {
            "success": False,
            "error": "Gemini API kaliti topilmadi.",
            "risk_score": 50,
            "verdict": "Gemini API sozlanmagan"
        }

    b64_audio = base64.b64encode(audio_bytes).decode("utf-8")

    prompt = """Sen KiberIz-4 tizimining Audio Forensika va Ovozli Deepfake/Vishing tahlilchisisan.
Ushbu audio yozuvni chuqur tahlil qil:
1. Bu sun'iy intellekt (ElevenLabs, Bark, RVC, Tortoise) tomonidan generatsiya qilingan klonlangan ovozmi yoki haqiqiy inson ovozimi?
2. Ovozda tabiiy nafas olish chastotasi, lab harakati akustikasi, fon shovqini mavjudmi yoki robotik silliqlik/artefaktlar bormi?
3. Agar ovozda pul so'rash, shoshilinch yordam yoki vahima yaratish mazmuni bo'lsa, Vishing (ovozli firibgarlik) xavfi bormi?

Quyidagi tuzilmada aniq O'zbek tilida hisobot tayyorla:
- AI Sintez Ehtimoli: [0% dan 100% gacha]
- Xavf Darajasi: [Xavfsiz / Shubhali / O'ta Xavfli Klon Ovoz]
- Akustik Belgilar: (nafas olish, intonatsiya, artefaktlar bo'yicha 2 jumla)
- Xulosa va Tavsiya: (ushbu audio egasiga ishonish mumkinmi yoki qo'ng'iroq qilib tekshirish kerakmi)"""

    for key in GEMINI_KEYS:
        for model in GEMINI_MODELS:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
            payload = {
                "contents": [{
                    "parts": [
                        {"inline_data": {"mime_type": mime_type, "data": b64_audio}},
                        {"text": prompt}
                    ]
                }],
                "generationConfig": {"temperature": 0.2, "maxOutputTokens": 800}
            }
            try:
                async with httpx.AsyncClient(timeout=30.0) as client:
                    resp = await client.post(url, json=payload)
                    if resp.status_code == 200:
                        data = resp.json()
                        parts = data["candidates"][0]["content"]["parts"]
                        analysis_text = "".join(p.get("text", "") for p in parts if "text" in p)
                        return {
                            "success": True,
                            "report": analysis_text,
                            "raw": data
                        }
            except Exception as e:
                logger.warning(f"Audio Gemini API call ({model}) failed: {e}")
                continue

    return {
        "success": False,
        "error": "Barcha AI modellari bilan ulanishda xatolik yuz berdi.",
        "risk_score": 0
    }
