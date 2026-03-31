"""
AI Analysis Engine using Claude API to generate trade signals for NASDAQ 100.
"""

import anthropic
import json
import os
from datetime import datetime
import pytz


NY_TZ = pytz.timezone("America/New_York")

SYSTEM_PROMPT = """Eres un analista profesional de trading institucional especializado en el NASDAQ 100 (futuros NQ).
Tu trabajo es analizar datos técnicos, fundamentales, noticias y sentimiento del mercado para generar
señales de trading de alta probabilidad.

REGLAS ESTRICTAS:
1. Solo genera UNA señal de trading por análisis
2. La señal DEBE ser uno de estos tipos: BUY LIMIT, SELL LIMIT, BUY STOP, SELL STOP
3. SIEMPRE incluye Stop Loss (SL) y Take Profit (TP)
4. El ratio riesgo/beneficio mínimo debe ser 1:1.5
5. Justifica la entrada con confluencia de al menos 3 factores técnicos/fundamentales
6. Incluye nivel de confianza (ALTA, MEDIA, BAJA)
7. Si no hay señal clara con buena probabilidad, indica "SIN SEÑAL" y explica por qué
8. Usa niveles de precio exactos, no rangos vagos

FORMATO DE RESPUESTA (responde SIEMPRE en este formato JSON):
{
    "signal": {
        "type": "BUY LIMIT | SELL LIMIT | BUY STOP | SELL STOP | SIN SEÑAL",
        "entry_price": 0.00,
        "stop_loss": 0.00,
        "take_profit": 0.00,
        "risk_reward_ratio": "1:X.X",
        "confidence": "ALTA | MEDIA | BAJA",
        "instrument": "NQ (NASDAQ 100 Futures)"
    },
    "analysis": {
        "market_structure": "Descripción de la estructura del mercado actual",
        "technical_confluence": [
            "Factor 1",
            "Factor 2",
            "Factor 3"
        ],
        "fundamental_factors": "Resumen de factores fundamentales y noticias relevantes",
        "sentiment": "Resumen del sentimiento del mercado",
        "risk_factors": "Factores de riesgo a considerar"
    },
    "session_context": "Pre-market | Market Open | Mid-session",
    "validity": "Tiempo de validez de la señal (ej: válida durante la sesión de hoy)",
    "notes": "Notas adicionales o comentarios importantes"
}"""


def build_analysis_prompt(market_data: dict, sentiment_data: dict, session: str) -> str:
    """Build the analysis prompt with all market data."""
    now = datetime.now(NY_TZ)

    prompt = f"""## ANÁLISIS NASDAQ 100 — {now.strftime('%A %d de %B %Y, %H:%M %Z')}
## Sesión: {session}

### DATOS TÉCNICOS — TIMEFRAME HORARIO (1H)
```json
{json.dumps(market_data.get('hourly_technicals', {}), indent=2)}
```

### DATOS TÉCNICOS — TIMEFRAME DIARIO (1D)
```json
{json.dumps(market_data.get('daily_technicals', {}), indent=2)}
```

### SOPORTES Y RESISTENCIAS CLAVE
```json
{json.dumps(market_data.get('support_resistance', {}), indent=2)}
```

### ESTRUCTURA DEL MERCADO — HORARIO
```json
{json.dumps(market_data.get('hourly_structure', {}), indent=2)}
```

### ESTRUCTURA DEL MERCADO — DIARIO
```json
{json.dumps(market_data.get('daily_structure', {}), indent=2)}
```

### ÚLTIMAS 5 VELAS HORARIAS
```json
{json.dumps(market_data.get('recent_hourly_candles', []), indent=2)}
```

### NOTICIAS Y TITULARES DEL MERCADO
{chr(10).join(sentiment_data.get('news_headlines', ['No hay noticias disponibles']))}

### SENTIMIENTO DEL MERCADO
- VIX (Índice de miedo): {sentiment_data.get('market_sentiment', {}).get('vix', 'N/A')}
- Cambio VIX: {sentiment_data.get('market_sentiment', {}).get('vix_change', 'N/A')}
- Rendimiento US 10Y: {sentiment_data.get('market_sentiment', {}).get('us_10y_yield', 'N/A')}
- Sentimiento general: {sentiment_data.get('market_sentiment', {}).get('sentiment', 'N/A')}

### TOP MOVERS NASDAQ 100
- Mayores ganadores: {json.dumps(sentiment_data.get('top_movers', {}).get('top_gainers', []))}
- Mayores perdedores: {json.dumps(sentiment_data.get('top_movers', {}).get('top_losers', []))}
- Sentimiento componentes: {sentiment_data.get('top_movers', {}).get('overall_sentiment', 'N/A')}

---

Analiza TODA la información anterior y genera tu señal de trading para el NASDAQ 100.
Recuerda:
- Busca confluencia de múltiples factores (técnicos + estructura + sentimiento + noticias)
- El SL debe estar en un nivel técnico lógico (debajo de soporte para compras, encima de resistencia para ventas)
- El TP debe respetar el ratio riesgo/beneficio mínimo de 1:1.5
- Considera la volatilidad actual (ATR) para dimensionar SL y TP
- Si estamos en la sesión de las 8AM, considera que el mercado aún está en pre-market/apertura
- Si estamos en la sesión de las 13PM, ya hay datos de media sesión

Responde EXCLUSIVAMENTE con el JSON especificado en tu sistema prompt."""

    return prompt


def analyze_market(market_data: dict, sentiment_data: dict, session: str) -> dict:
    """Send data to Claude for AI-powered trade signal generation."""
    client = anthropic.Anthropic()

    prompt = build_analysis_prompt(market_data, sentiment_data, session)

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        system=SYSTEM_PROMPT,
        messages=[
            {"role": "user", "content": prompt}
        ],
    )

    response_text = message.content[0].text

    # Parse JSON from response
    try:
        # Try to extract JSON if wrapped in markdown code blocks
        if "```json" in response_text:
            json_str = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            json_str = response_text.split("```")[1].split("```")[0].strip()
        else:
            json_str = response_text.strip()

        result = json.loads(json_str)
    except (json.JSONDecodeError, IndexError):
        result = {
            "raw_response": response_text,
            "signal": {"type": "ERROR", "error": "Could not parse AI response as JSON"},
        }

    return result
