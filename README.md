# NASDAQ 100 Trading Bot

Bot automatizado que analiza el mercado NASDAQ 100 de lunes a viernes a las **8:00 AM** y **1:00 PM hora de Nueva York**, generando señales de trading con IA.

## Qué analiza

- **Datos técnicos**: RSI, MACD, Bollinger Bands, ATR, Stochastic, ADX, medias móviles (SMA/EMA)
- **Estructura de mercado**: Higher Highs/Higher Lows, soportes y resistencias
- **Noticias**: Titulares de Yahoo Finance, CNBC, fuentes RSS financieras
- **Sentimiento**: VIX, rendimiento bonos US 10Y, top movers del NASDAQ 100
- **Análisis IA**: Claude genera una señal (Buy Limit, Sell Limit, Buy Stop, Sell Stop) con SL/TP

## Señales generadas

Cada análisis produce **una señal** con:
- Tipo: `BUY LIMIT`, `SELL LIMIT`, `BUY STOP`, `SELL STOP` o `SIN SEÑAL`
- Precio de entrada exacto
- Stop Loss (SL)
- Take Profit (TP)
- Ratio Riesgo/Beneficio (mínimo 1:1.5)
- Nivel de confianza (ALTA, MEDIA, BAJA)
- Justificación con confluencia de factores

## Instalación

```bash
# Clonar repositorio
git clone https://github.com/enzo-handly/Nasdaq100Bot.git
cd Nasdaq100Bot

# Crear entorno virtual
python3 -m venv .venv
source .venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env
# Editar .env con tu ANTHROPIC_API_KEY
```

## Uso

### Ejecución manual
```bash
# Análisis automático (detecta sesión por hora)
python main.py

# Forzar sesión específica
python main.py morning    # Análisis de 8 AM
python main.py afternoon  # Análisis de 1 PM
```

### Ejecución programada

**Opción 1 — Proceso en background (scheduler.py):**
```bash
python scheduler.py
```

**Opción 2 — Cron (recomendado para servidores):**
```bash
bash setup_cron.sh
```

## Notificaciones Telegram (opcional)

1. Crea un bot con [@BotFather](https://t.me/BotFather)
2. Obtén tu `chat_id` enviando un mensaje al bot y consultando la API
3. Configura en `.env`:
```
TELEGRAM_BOT_TOKEN=tu-token
TELEGRAM_CHAT_ID=tu-chat-id
```

## Estructura del proyecto

```
Nasdaq100Bot/
├── main.py              # Orquestador principal
├── scheduler.py         # Scheduler (proceso en background)
├── setup_cron.sh        # Configuración de cron jobs
├── requirements.txt     # Dependencias Python
├── .env.example         # Template de variables de entorno
├── src/
│   ├── market_data.py   # Datos de mercado y análisis técnico
│   ├── news_sentiment.py # Noticias y sentimiento
│   ├── ai_analyst.py    # Motor de análisis con Claude
│   └── notifier.py      # Notificaciones Telegram
└── output/              # Resultados JSON de cada análisis
```

## Disclaimer

Este bot es una herramienta de análisis y **no constituye asesoramiento financiero**. El trading de futuros conlleva riesgo significativo de pérdida. Usa las señales bajo tu propio criterio y gestión de riesgo.
