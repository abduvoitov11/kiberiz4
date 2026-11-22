#!/bin/bash
# KiberIz-4 Startup Script for Cloud Containers (Render, Railway, VPS)

# Agar BOT_TOKEN kiritilgan bo'lsa, Telegram botni orqa fonda ishga tushiramiz
if [ -n "$BOT_TOKEN" ]; then
    echo "🤖 Telegram bot orqa fonda ishga tushirilmoqda..."
    python3 bot/bot.py &
fi

# Asosiy veb-klient (FastAPI + Telegram Web A) ni portda ishga tushiramiz
PORT_TO_USE="${PORT:-8088}"
echo "🚀 KiberIz Veb-mijozi port $PORT_TO_USE da ishga tushirilmoqda..."
exec python3 client/run_client.py
