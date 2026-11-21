#!/usr/bin/env python3
"""
KiberIz-4 — Kiber-Qalqon Telegram Mijozi (Client Shield)
Ishga tushirish skripti.
"""
import sys
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import uvicorn
from client.config import SERVER_HOST, SERVER_PORT, API_ID

def main():
    print("=" * 65)
    print(" 🛡️  KIBERIZ-4 — KIBER-QALQON TELEGRAM MIJOZI (CLIENT SHIELD)")
    print("=" * 65)
    print(f" • Telegram API ID:  {API_ID}")
    print(f" • Dvigatel:         Telethon MTProto + Google Gemini AI")
    print(f" • Jonli Interfeys:  http://localhost:{SERVER_PORT}")
    print("=" * 65)
    print(" [i] Brauzeringizda ushbu havolani oching va Telegramga kiring.\n")

    uvicorn.run(
        "client.server:app",
        host=SERVER_HOST,
        port=SERVER_PORT,
        log_level="info"
    )

if __name__ == "__main__":
    main()
