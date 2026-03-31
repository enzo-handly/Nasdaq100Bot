"""
Optional notification module: sends trade signals via Telegram.
"""

import os
import requests
import json


def send_telegram_message(message: str) -> bool:
    """Send a message via Telegram bot."""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not token or not chat_id:
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "Markdown",
    }

    try:
        response = requests.post(url, json=payload, timeout=10)
        return response.status_code == 200
    except Exception:
        return False


def format_signal_message(analysis_result: dict) -> str:
    """Format the AI analysis result into a readable Telegram message."""
    signal = analysis_result.get("signal", {})
    analysis = analysis_result.get("analysis", {})

    signal_type = signal.get("type", "N/A")

    if signal_type == "SIN SEÑAL":
        msg = (
            "📊 *NASDAQ 100 — Análisis Completado*\n\n"
            "⚠️ *SIN SEÑAL*\n\n"
            f"📈 Estructura: {analysis.get('market_structure', 'N/A')}\n"
            f"💬 Sentimiento: {analysis.get('sentiment', 'N/A')}\n"
            f"📝 {analysis_result.get('notes', '')}"
        )
        return msg

    # Determine emoji based on signal type
    if "BUY" in signal_type:
        direction_emoji = "🟢"
    elif "SELL" in signal_type:
        direction_emoji = "🔴"
    else:
        direction_emoji = "⚪"

    confluence = analysis.get("technical_confluence", [])
    confluence_text = "\n".join(f"  • {f}" for f in confluence)

    msg = (
        f"📊 *NASDAQ 100 — SEÑAL DE TRADING*\n\n"
        f"{direction_emoji} *{signal_type}*\n"
        f"📍 Entrada: `{signal.get('entry_price', 'N/A')}`\n"
        f"🛑 Stop Loss: `{signal.get('stop_loss', 'N/A')}`\n"
        f"🎯 Take Profit: `{signal.get('take_profit', 'N/A')}`\n"
        f"⚖️ R:R: `{signal.get('risk_reward_ratio', 'N/A')}`\n"
        f"💪 Confianza: *{signal.get('confidence', 'N/A')}*\n\n"
        f"📈 *Estructura:* {analysis.get('market_structure', 'N/A')}\n\n"
        f"🔍 *Confluencia Técnica:*\n{confluence_text}\n\n"
        f"📰 *Fundamentales:* {analysis.get('fundamental_factors', 'N/A')}\n\n"
        f"💬 *Sentimiento:* {analysis.get('sentiment', 'N/A')}\n\n"
        f"⚠️ *Riesgos:* {analysis.get('risk_factors', 'N/A')}\n\n"
        f"🕐 Sesión: {analysis_result.get('session_context', 'N/A')}\n"
        f"⏳ Validez: {analysis_result.get('validity', 'N/A')}\n\n"
        f"📝 _{analysis_result.get('notes', '')}_"
    )

    return msg
