# 🛡️ KiberIz-4 — Kiber-Qalqon Telegram Mijozi (Client Shield)

Toshkent shahridagi 4-maktab o'quvchilari, o'qituvchilari va ota-onalarining shaxsiy Telegram akkauntlarini fishing, vishing (ovozli firibgarlik), shantaj va hisob o'g'irlashlardan real vaqtda himoya qiluvchi **Kiber-Himoyachi Telegram Mijozi**.

---

## 🚀 Texnologik Asos
* **MTProto Dvigateli:** `Telethon 1.45.0`
* **API Bog'lanish:** `.env` orqali `TELEGRAM_API_ID` va `TELEGRAM_API_HASH` (`my.telegram.org`)
* **Sun'iy Intellekt:** Google Gemini Multimodal Audio & Vision
* **Backend:** `FastAPI` + `WebSocket` (Real-time xavfsizlik oqimi)
* **Frontend:** Dark Glassmorphism Cyber UI (`Tailwind CSS`, `Lucide Icons`)

---

## 🌟 Asosiy Imkoniyatlar

1. **🛡️ Jonli Kiber-Qalqon (Live Shield):**
   * Telegramga kelayotgan har bir xabar real vaqtda skanerlanadi.
   * Qalbaki domenlar (`telegram-*.xyz`, `click-*.top`, `payme-*.site`, `emaktab-*.info`) va firibgarlik skriptlari ("sovrin yutdingiz", "sms kodni ayting", "falokat bo'ldi") darhol aniqlanib, foydalanuvchiga qizil signal beriladi.
2. **🔐 Akkaunt Xavfsizlik Auditi (Security Score):**
   * Barcha faol sessiyalar (qurilmalar, IP manzillar, hududlar) ro'yxati.
   * Telefon raqami va so'nggi faollik (Last Seen) maxfiylik tekshiruvi.
   * 0 dan 100% gacha bo'lgan Kiber-Gigiyena reytingi va tavsiyalar.
3. **🎙️ Audio Deepfake & Vishing Laboratoriyasi:**
   * Ovozli xabarlar (.ogg, .mp3, .wav) yuklanib, Gemini AI orqali ovoz klonlanganligi (AI sintezi) tekshiriladi.
4. **💬 Xavfsiz Telegram Chatlar:**
   * Suhbatlar ro'yxati va xabarlar oynasi. Har bir xabar yonida xavfsizlik nishoni ko'rsatiladi.
5. **🔍 Tezkor Havola & Matn Skanneri:**
   * Shubhali SMS yoki havolalarni bitta tugma bilan AI orqali tekshirish.

---

## 🛠️ Ishga Tushirish

```bash
cd KiberIz4
python3 client/run_client.py
```

Brauzerda oching:
👉 **`http://localhost:8088`**
