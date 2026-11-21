import re
import urllib.parse
import httpx
import logging
from typing import Dict, Any, List
from client.config import GEMINI_KEYS, GEMINI_MODELS

logger = logging.getLogger("phishing_shield")

# High-risk URL patterns and fake TLDs
SUSPICIOUS_DOMAINS = [
    r"telegram[a-z0-9\-]*\.(xyz|top|site|online|fun|click|link|space|tech|tk|ml|ga|cf|gq)",
    r"t\.me\/(joinchat|gift|airdrop|claim|bonus|ton)",
    r"click[\-a-z0-9]*\.(xyz|top|site|online|cc|su)",
    r"payme[\-a-z0-9]*\.(xyz|top|site|online|cc|su)",
    r"uzum[\-a-z0-9]*\.(xyz|top|site|online)",
    r"emaktab[\-a-z0-9]*\.(xyz|top|info|site)",
    r"kundalik[\-a-z0-9]*\.(xyz|top|site)",
    r"robux[\-a-z0-9]*\.",
    r"free[\-a-z0-9]*crypto\.",
    r"gift[\-a-z0-9]*premium\.",
    r"hamster[\-a-z0-9]*\.(xyz|top|io)",
    r"ton[\-a-z0-9]*claim\.",
    r"bonus[\-a-z0-9]*uz\."
]

# High-risk keywords & phrases (Uzbek & Russian)
SCAM_KEYWORDS = {
    "FINANCIAL_SCAM": [
        "kartangiz bloklandi", "kartangiz to'xtatildi", "pul yutdingiz", "sovrin yutdingiz",
        "prezident sovg'asi", "moddiy yordam", "kompensatsiya", "100 000 so'm", "500 000 so'm",
        "payme kodi", "click kodi", "karta raqamingiz", "cvv", "parolni yuboring",
        "sizga pul o'tkazishdi", "avariya bo'ldi", "falokat bo'ldi", "shoshilinch pul kerak",
        "карта заблокирована", "вы выиграли", "компенсация", "код из смс", "срочно переведи"
    ],
    "CREDENTIAL_THEFT": [
        "telegram kod", "kirish kodi", "tasdiqlash kodi", "ovoz bering", "tanlovda ovoz",
        "jiyanmga ovoz", "singlimga ovoz", "kodni ayting", "sessiyani tasdiqlang",
        "akkauntingiz o'chiriladi", "проголосуйте за", "код авторизации", "ваш аккаунт удалят"
    ],
    "BLACKMAIL_EXTORTION": [
        "video siz haqingizda", "sharmanda bo'lasiz", "videongiz tarqaldi", "suratlaringizni tarqataman",
        "yozishmalaringiz qo'limda", "kompromat", "barcha do'stlaringizga yuboraman", "shantaj",
        "видео с вами", "разошлю всем друзьям", "интимные фото"
    ],
    "FAKE_GIFTS": [
        "bepul telegram premium", "tekin premium", "sovrinli o'yin", "bepul robux",
        "ton airdrop", "kriptovalyuta tarqatilyapti", "бесплатный премиум", "раздача тон"
    ]
}

def extract_urls(text: str) -> List[str]:
    """Finds all URLs inside text."""
    if not text:
        return []
    url_pattern = r"(https?://[^\s]+|www\.[^\s]+|[a-zA-Z0-9][-a-zA-Z0-9]*\.[a-zA-Z]{2,}(?:/[^\s]*)?)"
    matches = re.findall(url_pattern, text)
    cleaned = []
    for u in matches:
        u_clean = u.rstrip(".,;!?:)'\"")
        if not u_clean.startswith("http"):
            u_clean = "https://" + u_clean
        cleaned.append(u_clean)
    return list(set(cleaned))

def scan_text_heuristics(text: str) -> Dict[str, Any]:
    """Fast local heuristic audit for phishing, scam, and social engineering."""
    if not text:
        return {"risk_score": 0, "risk_level": "SAFE", "flags": [], "verdict": "Matn bo'sh"}

    text_lower = text.lower()
    flags = []
    score = 0
    detected_categories = []

    # 1. URL Analysis
    urls = extract_urls(text)
    for url in urls:
        parsed = urllib.parse.urlparse(url)
        netloc = parsed.netloc.lower()

        # Check suspicious domain patterns
        for susp_pattern in SUSPICIOUS_DOMAINS:
            if re.search(susp_pattern, netloc):
                score += 55
                flags.append(f"Xavfli/qalbaki domen aniqlandi: {netloc}")
                detected_categories.append("MALICIOUS_DOMAIN")
                break

        # Check deceptive IP or raw numbers
        if re.match(r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}", netloc):
            score += 40
            flags.append(f"Xom IP-manzilli havola: {netloc}")

        # High-risk TLDs
        if any(netloc.endswith(tld) for tld in [".xyz", ".top", ".tk", ".ml", ".cf", ".click", ".pw", ".bid"]):
            score += 25
            flags.append(f"Shubhali bepul/arzon TLD zonasi: {netloc}")

    # 2. Keyword & Phrase Analysis
    for category, phrases in SCAM_KEYWORDS.items():
        for phrase in phrases:
            if phrase in text_lower:
                weight = 30 if category == "CREDENTIAL_THEFT" else 25
                score += weight
                flags.append(f"Shubhali ibora: '{phrase}' ({category})")
                detected_categories.append(category)
                break  # one hit per category is enough for weighting

    # Cap score at 100
    score = min(score, 100)

    if score >= 60:
        risk_level = "DANGEROUS"
        verdict = "🚨 DIQQAT: XABARDA YUQORI DARAJADAGI KIBER-XAVF ANIQLANDI!"
    elif score >= 25:
        risk_level = "SUSPICIOUS"
        verdict = "⚠️ DIQQAT: XABARDA SHUBHALI BELGILAR MAVJUD."
    else:
        risk_level = "SAFE"
        verdict = "✅ Xabarda ochiq kiber-xavf belgilari topilmadi."

    return {
        "risk_score": score,
        "risk_level": risk_level,
        "flags": flags,
        "categories": list(set(detected_categories)),
        "urls": urls,
        "verdict": verdict
    }

async def scan_with_gemini_ai(text: str, urls: List[str] = None) -> Dict[str, Any]:
    """Deep AI analysis using Google Gemini for context and psychological manipulation."""
    if not GEMINI_KEYS:
        return scan_text_heuristics(text)

    prompt = f"""Sen KiberIz-4 kiberxavfsizlik tahlilchisisan.
Quyidagi Telegram xabarini tahlil qil va unda:
1. Fishing (soxta havola, akkaunt o'g'irlash)
2. Ijtimoiy muhandislik (shoshiltirish, qo'rqitish, qarmoqqa ilintirish)
3. Soxta yutuq yoki sovg'a
4. Shantaj yoki tahdid belgilari bor-yo'qligini aniqla.

Tahlil qilinuvchi xabar:
\"\"\"{text}\"\"\"

Qisqa va aniq O'zbek tilida javob ber:
- Xavf darajasi: [Xavfsiz / Shubhali / O'ta Xavfli]
- Xavf bahosi: [0-100%]
- Aniqlangan tahdid turi: [Fishing / Firibgarlik / Shantaj / Yo'q]
- Tushuntirish (2-3 jumla):
- Foydalanuvchiga maslahat:"""

    for key in GEMINI_KEYS:
        for model in GEMINI_MODELS:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.2, "maxOutputTokens": 600}
            }
            try:
                async with httpx.AsyncClient(timeout=15.0) as client:
                    resp = await client.post(url, json=payload)
                    if resp.status_code == 200:
                        data = resp.json()
                        parts = data["candidates"][0]["content"]["parts"]
                        ai_text = "".join(p.get("text", "") for p in parts if "text" in p)
                        local_res = scan_text_heuristics(text)
                        local_res["ai_report"] = ai_text
                        return local_res
            except Exception as e:
                logger.warning(f"Gemini API attempt ({model}) failed: {e}")
                continue

    # Fallback to local heuristic
    return scan_text_heuristics(text)
