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

    exp_parts = [verdict]
    if flags:
        exp_parts.append("\nAniqlangan belgilar:\n" + "\n".join(f"• {f}" for f in flags))
    explanation = "\n".join(exp_parts)

    return {
        "risk_score": score,
        "risk_level": risk_level,
        "flags": flags,
        "categories": list(set(detected_categories)),
        "urls": urls,
        "verdict": verdict,
        "explanation": explanation
    }

async def scan_with_gemini_ai(text: str, urls: List[str] = None) -> Dict[str, Any]:
    """Deep analysis for context, phishing links, and psychological extortion."""
    if not GEMINI_KEYS:
        return scan_text_heuristics(text)

    prompt = f"""Sen KiberIz kiberxavfsizlik tahlilchisisan.
Quyidagi xabarni o'ta e'tiborli va chuqur tahlil qil. Unda:
1. Fishing va soxta havolalar (Telegram akkauntini o'g'irlash, soxta sahifalar)
2. Ijtimoiy muhandislik va manipulyatsiya (shoshiltirish, qo'rqitish, qarmoqqa ilintirish, aldov)
3. Soxta moddiy yordam, pul yutug'i, sovg'a yoki Telegram Premium
4. Shantaj, tahdid va tovlamachilik
5. Bank kartasi yoki tasdiqlash kodini so'rash belgilari bor-yo'qligini aniqla.

Tahlil qilinuvchi xabar:
\"\"\"{text}\"\"\"

O'zbek tilida aniq va lo'nda tahlil ber:
- Xavf darajasi: [Xavfsiz / Shubhali / O'ta Xavfli]
- Xavf bahosi: [0-100%]
- Aniqlangan tahdid: [Fishing / Firibgarlik / Shantaj / Ijtimoiy muhandislik / Yo'q]
- Tushuntirish: [Nima uchun xavfli yoki xavfsiz ekanligi haqida 2-3 jumla]
- Tavsiya: [Foydalanuvchi nima qilishi kerakligi haqida aniq ko'rsatma]"""

    for key in GEMINI_KEYS:
        for model in GEMINI_MODELS:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.1, "maxOutputTokens": 600}
            }
            try:
                async with httpx.AsyncClient(timeout=15.0) as client:
                    resp = await client.post(url, json=payload)
                    if resp.status_code == 200:
                        data = resp.json()
                        parts = data["candidates"][0]["content"]["parts"]
                        ai_text = "".join(p.get("text", "") for p in parts if "text" in p)
                        local_res = scan_text_heuristics(text)

                        # Parse score attentively
                        score_match = re.search(r"Xavf bahosi[^\d\n\r]*(\d+)", ai_text, re.IGNORECASE)
                        ai_score = int(score_match.group(1)) if score_match else 0
                        if ai_score == 0:
                            if re.search(r"o['`ʻ]?ta xavfli|yuqori\s*xavf", ai_text, re.IGNORECASE):
                                ai_score = 90
                            elif re.search(r"shubhali|o['`ʻ]?rta", ai_text, re.IGNORECASE):
                                ai_score = 45

                        final_score = max(local_res.get("risk_score", 0), ai_score)
                        local_res["risk_score"] = min(final_score, 100)

                        if local_res["risk_score"] >= 60:
                            local_res["risk_level"] = "DANGEROUS"
                            local_res["verdict"] = "🚨 DIQQAT: XABARDA YUQORI DARAJADAGI KIBER-XAVF VA FIRIBGARLIK ANIQLANDI!"
                        elif local_res["risk_score"] >= 25:
                            local_res["risk_level"] = "SUSPICIOUS"
                            local_res["verdict"] = "⚠️ DIQQAT: XABARDA SHUBHALI BELGILAR MAVJUD."
                        else:
                            local_res["risk_level"] = "SAFE"
                            local_res["verdict"] = "✅ Xabarda ochiq kiber-xavf belgilari topilmadi."

                        # Parse threat
                        threat_match = re.search(r"Aniqlangan tahdid(?:\s*turi)?:\s*\*?([^\n\r]+)", ai_text, re.IGNORECASE)
                        if threat_match:
                            threat_type = threat_match.group(1).strip().strip("*")
                            if threat_type and threat_type.lower() not in ["yo'q", "yo‘q", "yo`q", "mavjud emas", "none", "xavfsiz"]:
                                if not any(threat_type.lower() in f.lower() for f in local_res["flags"]):
                                    local_res["flags"].append(f"Tahdid turi: {threat_type}")

                        # Clean explanation & advice (remove any Gemini/AI/API mentions)
                        clean_text = ai_text.replace("**", "").replace("###", "")
                        clean_text = re.sub(r"(?i)\bgemini\b", "Kiber-Qalqon", clean_text)
                        clean_text = re.sub(r"(?i)\bAI\b", "tizim", clean_text)
                        clean_text = re.sub(r"(?i)\bAPI\s*kalit[^\n]*", "", clean_text)

                        local_res["explanation"] = clean_text.strip()
                        local_res["ai_report"] = clean_text.strip()
                        return local_res
            except Exception as e:
                logger.warning(f"Scan attempt failed: {e}")
                continue

    # Fallback to local heuristic
    return scan_text_heuristics(text)
