"""
Module for fetching NASDAQ-related news and market sentiment from free sources.
"""

import requests
import feedparser
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import pytz
import json


NY_TZ = pytz.timezone("America/New_York")


def fetch_rss_news(url: str, max_items: int = 5) -> list[dict]:
    """Fetch news from an RSS feed."""
    try:
        feed = feedparser.parse(url)
        articles = []
        for entry in feed.entries[:max_items]:
            articles.append({
                "title": entry.get("title", ""),
                "summary": entry.get("summary", "")[:300] if entry.get("summary") else "",
                "published": entry.get("published", ""),
                "source": feed.feed.get("title", "Unknown"),
            })
        return articles
    except Exception:
        return []


def get_market_news() -> list[dict]:
    """Aggregate financial news from multiple free RSS sources."""
    rss_feeds = [
        "https://feeds.finance.yahoo.com/rss/2.0/headline?s=NQ%3DF,QQQ,AAPL,MSFT,NVDA,GOOGL,AMZN,META&region=US&lang=en-US",
        "https://feeds.finance.yahoo.com/rss/2.0/headline?s=%5EIXIC&region=US&lang=en-US",
        "https://www.cnbc.com/id/100003114/device/rss/rss.html",  # US Markets
        "https://www.investing.com/rss/news_301.rss",  # Stock Market News
    ]

    all_news = []
    for feed_url in rss_feeds:
        articles = fetch_rss_news(feed_url, max_items=5)
        all_news.extend(articles)

    # Deduplicate by title similarity
    seen_titles = set()
    unique_news = []
    for article in all_news:
        title_key = article["title"].lower()[:50]
        if title_key not in seen_titles:
            seen_titles.add(title_key)
            unique_news.append(article)

    return unique_news[:15]


def get_fear_greed_proxy() -> dict:
    """Get market sentiment proxy using VIX and market breadth."""
    try:
        import yfinance as yf

        # VIX - Fear index
        vix = yf.Ticker("^VIX")
        vix_data = vix.history(period="5d")
        vix_current = round(vix_data["Close"].iloc[-1], 2) if not vix_data.empty else None
        vix_prev = round(vix_data["Close"].iloc[-2], 2) if len(vix_data) > 1 else None

        # US Dollar Index proxy (UUP ETF)
        dxy = yf.Ticker("UUP")
        dxy_data = dxy.history(period="5d")
        dxy_current = round(dxy_data["Close"].iloc[-1], 2) if not dxy_data.empty else None

        # US 10-Year Treasury Yield
        tny = yf.Ticker("^TNX")
        tny_data = tny.history(period="5d")
        yield_10y = round(tny_data["Close"].iloc[-1], 2) if not tny_data.empty else None

        # Determine sentiment level
        sentiment = "neutral"
        if vix_current:
            if vix_current < 15:
                sentiment = "extreme_greed"
            elif vix_current < 20:
                sentiment = "greed"
            elif vix_current < 25:
                sentiment = "neutral"
            elif vix_current < 30:
                sentiment = "fear"
            else:
                sentiment = "extreme_fear"

        return {
            "vix": vix_current,
            "vix_change": round(vix_current - vix_prev, 2) if vix_current and vix_prev else None,
            "dxy_uup": dxy_current,
            "us_10y_yield": yield_10y,
            "sentiment": sentiment,
        }
    except Exception as e:
        return {"error": str(e), "sentiment": "unknown"}


def get_top_nasdaq_movers() -> dict:
    """Get top NASDAQ 100 movers (gainers/losers) from key components."""
    import yfinance as yf

    top_components = [
        "AAPL", "MSFT", "NVDA", "GOOGL", "AMZN", "META", "TSLA",
        "AVGO", "COST", "NFLX", "AMD", "QCOM", "ADBE", "CRM", "INTC",
    ]

    movers = []
    tickers = yf.Tickers(" ".join(top_components))

    for symbol in top_components:
        try:
            hist = tickers.tickers[symbol].history(period="2d")
            if len(hist) >= 2:
                prev_close = hist["Close"].iloc[-2]
                current = hist["Close"].iloc[-1]
                change_pct = round(((current - prev_close) / prev_close) * 100, 2)
                movers.append({
                    "symbol": symbol,
                    "price": round(current, 2),
                    "change_pct": change_pct,
                })
        except Exception:
            continue

    movers.sort(key=lambda x: x["change_pct"], reverse=True)

    return {
        "top_gainers": movers[:3],
        "top_losers": movers[-3:],
        "overall_sentiment": (
            "bullish" if sum(m["change_pct"] for m in movers) > 0 else "bearish"
        ),
    }


def get_full_sentiment_analysis() -> dict:
    """Run complete news and sentiment analysis."""
    news = get_market_news()
    fear_greed = get_fear_greed_proxy()
    movers = get_top_nasdaq_movers()

    # Create news summary for AI analysis
    news_summary = []
    for article in news[:10]:
        news_summary.append(f"- {article['title']}")

    return {
        "news_headlines": news_summary,
        "news_articles": news[:10],
        "market_sentiment": fear_greed,
        "top_movers": movers,
    }
