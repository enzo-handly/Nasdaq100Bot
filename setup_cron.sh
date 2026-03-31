#!/bin/bash
# =============================================================
# NASDAQ 100 Bot — Cron Setup Script
# Configures cron jobs for 8:00 AM and 1:00 PM New York time
# =============================================================
#
# USAGE: bash setup_cron.sh
#
# This script sets up two cron jobs using New York timezone.
# Adjust the Python path and project directory as needed.

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
PYTHON_BIN="${PROJECT_DIR}/.venv/bin/python"

# Check if python exists in venv, fallback to system python
if [ ! -f "$PYTHON_BIN" ]; then
    PYTHON_BIN="$(which python3)"
fi

echo "📁 Project directory: $PROJECT_DIR"
echo "🐍 Python binary: $PYTHON_BIN"

# Create cron entries
# 8:00 AM ET = 12:00 UTC (EST) or 12:00 UTC (EDT adjusted)
# 1:00 PM ET = 17:00 UTC (EST) or 17:00 UTC (EDT adjusted)
# Using CRON_TZ to handle timezone properly

CRON_ENTRIES="
# NASDAQ 100 Bot — Automated Market Analysis
# Runs Mon-Fri at 8:00 AM and 1:00 PM New York time
CRON_TZ=America/New_York
0 8 * * 1-5 cd ${PROJECT_DIR} && ${PYTHON_BIN} main.py morning >> ${PROJECT_DIR}/output/cron.log 2>&1
0 13 * * 1-5 cd ${PROJECT_DIR} && ${PYTHON_BIN} main.py afternoon >> ${PROJECT_DIR}/output/cron.log 2>&1
"

# Show what will be installed
echo ""
echo "📋 Cron entries to install:"
echo "$CRON_ENTRIES"
echo ""

# Ask for confirmation
read -p "¿Instalar estos cron jobs? (y/n): " confirm
if [ "$confirm" = "y" ] || [ "$confirm" = "Y" ]; then
    # Preserve existing cron jobs and add new ones
    (crontab -l 2>/dev/null | grep -v "NASDAQ 100 Bot"; echo "$CRON_ENTRIES") | crontab -
    echo "✅ Cron jobs instalados correctamente"
    echo ""
    echo "📋 Cron actual:"
    crontab -l
else
    echo "❌ Instalación cancelada"
fi
