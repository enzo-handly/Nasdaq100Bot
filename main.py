"""
NASDAQ 100 Trading Bot — Main Orchestrator
Runs market analysis at 8 AM and 1 PM New York time, Monday to Friday.
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path

import pytz
from dotenv import load_dotenv

from src.market_data import get_full_market_analysis
from src.news_sentiment import get_full_sentiment_analysis
from src.ai_analyst import analyze_market
from src.notifier import send_telegram_message, format_signal_message


load_dotenv()

NY_TZ = pytz.timezone("America/New_York")
OUTPUT_DIR = Path(__file__).parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)


def run_analysis(session: str = "auto") -> dict:
    """Execute the full analysis pipeline."""
    now = datetime.now(NY_TZ)

    if session == "auto":
        if now.hour < 12:
            session = "Pre-Market / Apertura (8:00 AM ET)"
        else:
            session = "Media Sesión (1:00 PM ET)"

    print(f"\n{'='*60}")
    print(f"  NASDAQ 100 Bot — Análisis de Mercado")
    print(f"  {now.strftime('%A %d %B %Y — %H:%M:%S %Z')}")
    print(f"  Sesión: {session}")
    print(f"{'='*60}\n")

    # Step 1: Fetch market data
    print("[1/4] Obteniendo datos de mercado...")
    try:
        market_data = get_full_market_analysis()
        print(f"  ✓ Precio actual: {market_data['hourly_technicals'].get('current_price', 'N/A')}")
        print(f"  ✓ RSI(14): {market_data['hourly_technicals'].get('rsi_14', 'N/A')}")
        print(f"  ✓ Estructura diaria: {market_data['daily_structure'].get('structure', 'N/A')}")
    except Exception as e:
        print(f"  ✗ Error obteniendo datos de mercado: {e}")
        return {"error": f"Market data error: {e}"}

    # Step 2: Fetch news and sentiment
    print("\n[2/4] Analizando noticias y sentimiento...")
    try:
        sentiment_data = get_full_sentiment_analysis()
        print(f"  ✓ Noticias encontradas: {len(sentiment_data.get('news_headlines', []))}")
        print(f"  ✓ VIX: {sentiment_data.get('market_sentiment', {}).get('vix', 'N/A')}")
        print(f"  ✓ Sentimiento: {sentiment_data.get('market_sentiment', {}).get('sentiment', 'N/A')}")
    except Exception as e:
        print(f"  ✗ Error obteniendo sentimiento: {e}")
        sentiment_data = {"news_headlines": [], "market_sentiment": {}, "top_movers": {}}

    # Step 3: AI Analysis
    print("\n[3/4] Generando señal con IA (Claude)...")
    try:
        result = analyze_market(market_data, sentiment_data, session)
        signal = result.get("signal", {})
        print(f"  ✓ Señal: {signal.get('type', 'N/A')}")
        print(f"  ✓ Entrada: {signal.get('entry_price', 'N/A')}")
        print(f"  ✓ SL: {signal.get('stop_loss', 'N/A')}")
        print(f"  ✓ TP: {signal.get('take_profit', 'N/A')}")
        print(f"  ✓ Confianza: {signal.get('confidence', 'N/A')}")
    except Exception as e:
        print(f"  ✗ Error en análisis IA: {e}")
        return {"error": f"AI analysis error: {e}"}

    # Step 4: Save and notify
    print("\n[4/4] Guardando resultados y notificando...")

    # Save to file
    filename = now.strftime("analysis_%Y%m%d_%H%M.json")
    output_path = OUTPUT_DIR / filename
    full_result = {
        "timestamp": now.isoformat(),
        "session": session,
        "market_data": market_data,
        "sentiment_data": {
            "news_headlines": sentiment_data.get("news_headlines", []),
            "market_sentiment": sentiment_data.get("market_sentiment", {}),
            "top_movers": sentiment_data.get("top_movers", {}),
        },
        "ai_analysis": result,
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(full_result, f, indent=2, ensure_ascii=False, default=str)
    print(f"  ✓ Guardado en: {output_path}")

    # Send Telegram notification
    telegram_msg = format_signal_message(result)
    if send_telegram_message(telegram_msg):
        print("  ✓ Notificación Telegram enviada")
    else:
        print("  ⚠ Telegram no configurado o error al enviar")

    # Print summary
    print(f"\n{'='*60}")
    print("  RESUMEN DE LA SEÑAL")
    print(f"{'='*60}")
    print(telegram_msg.replace("*", "").replace("`", "").replace("_", ""))
    print(f"{'='*60}\n")

    return result


def main():
    """Entry point — can run manually or be called by scheduler."""
    session = "auto"
    if len(sys.argv) > 1:
        if sys.argv[1] == "morning":
            session = "Pre-Market / Apertura (8:00 AM ET)"
        elif sys.argv[1] == "afternoon":
            session = "Media Sesión (1:00 PM ET)"
        else:
            session = sys.argv[1]

    run_analysis(session)


if __name__ == "__main__":
    main()
