#!/bin/bash
# KiberIz-4 Startup Script for Cloud Containers (Render, Railway, VPS)

# Telegram botni orqa fonda PORTsiz ishga tushiramiz (PORT asosiy veb-mijoz uchun qolishi shart)
if [ -n "$BOT_TOKEN" ]; then
    echo "🤖 Telegram bot orqa fonda ishga tushirilmoqda..."
    PORT="" python3 bot/bot.py &
fi

# Asosiy veb-klient (FastAPI + Telegram Web A) ni portda ishga tushiramiz
PORT_TO_USE="${PORT:-8088}"
echo "🚀 KiberIz Veb-mijozi port $PORT_TO_USE da ishga tushirilmoqda..."
exec python3 client/run_client.py
