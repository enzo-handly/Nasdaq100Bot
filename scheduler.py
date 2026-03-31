"""
Scheduler — Runs NASDAQ 100 analysis at 8:00 AM and 1:00 PM New York time, Mon-Fri.
Can run as a long-lived process or be triggered via cron.
"""

import schedule
import time
from datetime import datetime

import pytz

from main import run_analysis


NY_TZ = pytz.timezone("America/New_York")


def morning_analysis():
    """8:00 AM ET analysis — Pre-market / Opening session."""
    now = datetime.now(NY_TZ)
    if now.weekday() < 5:  # Monday=0 to Friday=4
        print(f"\n🔔 Ejecutando análisis matutino — {now.strftime('%H:%M %Z')}")
        run_analysis("Pre-Market / Apertura (8:00 AM ET)")
    else:
        print(f"⏭ Fin de semana ({now.strftime('%A')}) — análisis omitido")


def afternoon_analysis():
    """1:00 PM ET analysis — Mid-session."""
    now = datetime.now(NY_TZ)
    if now.weekday() < 5:
        print(f"\n🔔 Ejecutando análisis de media sesión — {now.strftime('%H:%M %Z')}")
        run_analysis("Media Sesión (1:00 PM ET)")
    else:
        print(f"⏭ Fin de semana ({now.strftime('%A')}) — análisis omitido")


def start_scheduler():
    """Start the schedule loop. Times are in New York timezone."""
    print("=" * 60)
    print("  NASDAQ 100 Bot — Scheduler Iniciado")
    print(f"  Hora actual NY: {datetime.now(NY_TZ).strftime('%Y-%m-%d %H:%M:%S %Z')}")
    print("  Horarios programados:")
    print("    • 08:00 AM ET — Análisis Pre-Market")
    print("    • 01:00 PM ET — Análisis Media Sesión")
    print("    • Solo Lunes a Viernes")
    print("=" * 60)

    # Schedule uses local system time, so we need to convert NY times
    # For simplicity, we check NY time inside the job functions
    # and schedule every hour to catch the right times
    schedule.every().day.at("08:00").do(morning_analysis)
    schedule.every().day.at("13:00").do(afternoon_analysis)

    # NOTE: The above times assume the system clock is set to America/New_York.
    # If running on a server in a different timezone, use cron instead (see below).

    while True:
        schedule.run_pending()
        time.sleep(30)


if __name__ == "__main__":
    start_scheduler()
