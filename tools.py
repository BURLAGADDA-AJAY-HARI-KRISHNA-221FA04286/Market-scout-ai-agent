"""
API tool wrappers for Market Scout Agent v3.1 — INDUSTRY GRADE.
Handles Serper (search), NewsAPI (news), and Alpha Vantage (stocks) integrations.
Includes robust retry logic, data enrichment, quality scoring, and rate limiting.

Updated: Feb 2026 — Added inter-call delays for Serper, better error recovery.
"""
import json
import time
import requests
from typing import Optional, List
from config import (
    SERP_API_KEY, NEWSAPI_KEY, ALPHA_VANTAGE_KEY,
    API_TIMEOUT, MAX_SERPER_RESULTS, MAX_NEWS_ARTICLES,
    SERPER_DELAY,
)


# ---------------------------------------------------------------------------
# RETRY WRAPPER  (with rate-limit awareness)
# ---------------------------------------------------------------------------
def _request_with_retry(method, url, max_retries=3, delay=1.5, **kwargs):
    """Execute HTTP request with exponential back-off retry and 429 handling."""
    kwargs.setdefault("timeout", API_TIMEOUT)
    last_err = None
    for attempt in range(max_retries):
        try:
            if method == "GET":
                resp = requests.get(url, **kwargs)
            else:
                resp = requests.post(url, **kwargs)

            # Handle rate limiting explicitly
            if resp.status_code == 429:
                retry_after = resp.headers.get("Retry-After")
                wait = int(retry_after) if retry_after else delay * (2 ** attempt + 5)
                time.sleep(wait)
                continue

            resp.raise_for_status()
            return resp.json()
        except requests.exceptions.HTTPError as e:
            last_err = e
            if hasattr(e, 'response') and e.response is not None:
                status = e.response.status_code
                if status == 429:
                    time.sleep(delay * (2 ** attempt + 5))
                    continue
                elif status in (401, 403):
                    return {"error": f"Authentication failed (HTTP {status}). Check API key."}
                elif status >= 500:
                    # Server error — retry with backoff
                    if attempt < max_retries - 1:
                        time.sleep(delay * (attempt + 1))
                    continue
            if attempt < max_retries - 1:
                time.sleep(delay * (attempt + 1))
        except requests.exceptions.ConnectionError as e:
            last_err = e
            if attempt < max_retries - 1:
                time.sleep(delay * (attempt + 1))
        except requests.exceptions.Timeout as e:
            last_err = e
            if attempt < max_retries - 1:
                time.sleep(delay * (attempt + 1))
        except requests.exceptions.RequestException as e:
            last_err = e
            if attempt < max_retries - 1:
                time.sleep(delay * (attempt + 1))
    return {"error": str(last_err)}


# ---------------------------------------------------------------------------
# SERPER SEARCH (Web, News, Images)
# ---------------------------------------------------------------------------
_last_serper_call = 0.0


def search_serper(query: str, num_results: int = MAX_SERPER_RESULTS,
                  search_type: str = "search", gl: str = "", hl: str = "en") -> dict:
    """
    Search the web using Serper API with retry, geo-targeting, and rate limiting.

    Args:
        query: Search query string
        num_results: Number of results to return
        search_type: 'search', 'news', 'images'
        gl: Google country code (e.g. 'in', 'us')
        hl: Language code
    Returns:
        dict with search results
    """
    global _last_serper_call

    if not SERP_API_KEY:
        return {"error": "SERP_API_KEY not configured", "organic": []}

    # Rate limit: enforce delay between calls
    now = time.time()
    elapsed = now - _last_serper_call
    if elapsed < SERPER_DELAY:
        time.sleep(SERPER_DELAY - elapsed)
    _last_serper_call = time.time()

    url = f"https://google.serper.dev/{search_type}"
    headers = {
        "X-API-KEY": SERP_API_KEY,
        "Content-Type": "application/json",
    }
    payload = {"q": query, "num": num_results, "hl": hl}
    if gl:
        payload["gl"] = gl

    result = _request_with_retry("POST", url, headers=headers, json=payload)
    # Normalise: always have an 'organic' key
    if "organic" not in result and "error" not in result:
        result["organic"] = []
    return result


# ---------------------------------------------------------------------------
# NEWS API
# ---------------------------------------------------------------------------
def search_news(query: str, page_size: int = MAX_NEWS_ARTICLES,
                sort_by: str = "relevancy") -> dict:
    """Fetch news articles using NewsAPI with retry."""
    if not NEWSAPI_KEY:
        return {"error": "NEWSAPI_KEY not configured", "articles": []}

    url = "https://newsapi.org/v2/everything"
    params = {
        "q": query,
        "pageSize": page_size,
        "sortBy": sort_by,
        "apiKey": NEWSAPI_KEY,
        "language": "en",
    }
    result = _request_with_retry("GET", url, params=params)
    if "articles" not in result and "error" not in result:
        result["articles"] = []
    return result


# ---------------------------------------------------------------------------
# ALPHA VANTAGE
# ---------------------------------------------------------------------------
def get_stock_data(symbol: str, function: str = "GLOBAL_QUOTE") -> dict:
    """Get stock/financial data from Alpha Vantage."""
    if not ALPHA_VANTAGE_KEY:
        return {"error": "ALPHA_VANTAGE_KEY not configured"}

    url = "https://www.alphavantage.co/query"
    params = {"function": function, "symbol": symbol, "apikey": ALPHA_VANTAGE_KEY}
    return _request_with_retry("GET", url, params=params)


def get_exchange_rate(from_currency: str = "USD", to_currency: str = "INR") -> dict:
    """Get currency exchange rate."""
    if not ALPHA_VANTAGE_KEY:
        return {"error": "ALPHA_VANTAGE_KEY not configured"}

    url = "https://www.alphavantage.co/query"
    params = {
        "function": "CURRENCY_EXCHANGE_RATE",
        "from_currency": from_currency,
        "to_currency": to_currency,
        "apikey": ALPHA_VANTAGE_KEY,
    }
    return _request_with_retry("GET", url, params=params)


# ---------------------------------------------------------------------------
# ENHANCED AGGREGATE SEARCH
# ---------------------------------------------------------------------------
_GL_MAP = {
    "India": "in", "USA": "us", "Europe": "uk", "Global": "",
    "Southeast Asia": "sg", "Middle East": "ae", "Custom": "",
}


def aggregate_search_data(query: str, location: str = "India") -> dict:
    """
    Run FIVE targeted searches and aggregate results for comprehensive data.
    Uses geo-targeting and more specific query templates for better quality.
    Rate-limited between calls via SERPER_DELAY.
    """
    gl = _GL_MAP.get(location, "")
    loc_label = f" {location}" if location not in ("Global", "Custom") else ""

    # 1. Market sizing & trends
    web_results = search_serper(
        f"{query}{loc_label} market size revenue growth rate CAGR 2025 2026",
        num_results=MAX_SERPER_RESULTS, gl=gl,
    )

    # 2. Competitor intelligence
    competitor_results = search_serper(
        f"{query}{loc_label} top companies competitors market share leaders",
        num_results=MAX_SERPER_RESULTS, gl=gl,
    )

    # 3. Pricing intelligence
    pricing_results = search_serper(
        f"{query}{loc_label} pricing price list cost comparison average price",
        num_results=MAX_SERPER_RESULTS, gl=gl,
    )

    # 4. News feed (NewsAPI)
    news_results = search_news(query, page_size=MAX_NEWS_ARTICLES)

    # 5. Serper news (supplementary, more recent)
    serper_news = search_serper(
        f"{query}{loc_label} latest news 2026",
        search_type="news", gl=gl,
    )

    return {
        "web_results": web_results,
        "competitor_results": competitor_results,
        "pricing_results": pricing_results,
        "news_results": news_results,
        "serper_news": serper_news,
        "query": query,
        "location": location,
    }


# ---------------------------------------------------------------------------
# FORMATTING HELPERS
# ---------------------------------------------------------------------------
def format_serper_results(results: dict) -> str:
    """Format Serper search results into enriched text for LLM analysis."""
    if "error" in results:
        return f"Search error: {results['error']}"

    parts: list[str] = []

    for idx, item in enumerate(results.get("organic", []), 1):
        title = item.get("title", "")
        snippet = item.get("snippet", "")
        link = item.get("link", "")
        date = item.get("date", "")
        date_str = f" | Date: {date}" if date else ""
        parts.append(f"[{idx}] {title}\n{snippet}\nSource: {link}{date_str}\n")

    # Knowledge graph
    kg = results.get("knowledgeGraph", {})
    if kg:
        parts.append(f"\n📊 Knowledge Graph: {kg.get('title', '')}")
        parts.append(f"Description: {kg.get('description', '')}")
        for k, v in kg.get("attributes", {}).items():
            parts.append(f"  • {k}: {v}")

    # Answer box
    answer = results.get("answerBox", {})
    if answer:
        parts.append(
            f"\n💡 Quick Answer: {answer.get('answer', answer.get('snippet', ''))}"
        )

    # People Also Ask
    paa = results.get("peopleAlsoAsk", [])
    if paa:
        parts.append("\n❓ People Also Ask:")
        for item in paa[:3]:
            parts.append(f"  Q: {item.get('question', '')}")
            parts.append(f"  A: {item.get('snippet', '')}")

    return "\n".join(parts) if parts else "No results found."


def format_news_results(results: dict) -> str:
    """Format NewsAPI results into enriched text for LLM analysis."""
    if "error" in results:
        return f"News error: {results['error']}"

    parts: list[str] = []
    for article in results.get("articles", [])[:20]:
        title = article.get("title", "")
        if title and title != "[Removed]":
            description = article.get("description", "") or ""
            source = article.get("source", {}).get("name", "Unknown")
            published = article.get("publishedAt", "")[:10]
            url = article.get("url", "")
            parts.append(
                f"📰 [{source} | {published}] {title}\n{description}\nURL: {url}\n"
            )

    return "\n".join(parts) if parts else "No news articles found."


# ---------------------------------------------------------------------------
# DATA QUALITY SCORING
# ---------------------------------------------------------------------------
def score_data_quality(raw_data: dict) -> dict:
    """
    Score the quality/completeness of the collected data to show in UI.
    Returns scores out of 100 for each dimension.
    """
    web_count = len(raw_data.get("web_results", {}).get("organic", []))
    comp_count = len(raw_data.get("competitor_results", {}).get("organic", []))
    news_count = len(raw_data.get("news_results", {}).get("articles", []))
    pricing_count = len(raw_data.get("pricing_results", {}).get("organic", []))

    web_score = min(100, web_count * 10)
    comp_score = min(100, comp_count * 10)
    news_score = min(100, news_count * 5)
    pricing_score = min(100, pricing_count * 10)

    overall = int((web_score + comp_score + news_score + pricing_score) / 4)

    return {
        "overall": overall,
        "web": web_score,
        "competitor": comp_score,
        "news": news_score,
        "pricing": pricing_score,
        "source_counts": {
            "web": web_count,
            "competitor": comp_count,
            "news": news_count,
            "pricing": pricing_count,
        },
    }
