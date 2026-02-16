"""
NEW FEATURE TOOLS v3.1: Stock prices, AI-powered social sentiment,
LightGBM forecasting (with search-derived data), GST calculator.

Updated: Feb 2026 — Optimized API usage, skip Gemini call for thin data.
"""
import re


def get_live_stock_prices(company_names: list, market: str = "India") -> dict:
    """Fetch live stock prices for given companies using yfinance."""
    try:
        import yfinance as yf
    except ImportError:
        return {"error": "yfinance not installed"}

    # Expanded Indian stock symbol map
    symbol_map = {
        "ola": "OLA.NS", "ola electric": "OLA.NS",
        "ather": "ATHER.NS", "ather energy": "ATHER.NS",
        "hero": "HEROMOTOCO.NS", "hero motocorp": "HEROMOTOCO.NS",
        "hero electric": "HEROMOTOCO.NS",
        "bajaj": "BAJAJ-AUTO.NS", "bajaj auto": "BAJAJ-AUTO.NS",
        "tvs": "TVSMOTOR.NS", "tvs motor": "TVSMOTOR.NS",
        "tata": "TATAMOTORS.NS", "tata motors": "TATAMOTORS.NS",
        "mahindra": "M&M.NS", "m&m": "M&M.NS",
        "reliance": "RELIANCE.NS", "reliance industries": "RELIANCE.NS",
        "infosys": "INFY.NS", "tcs": "TCS.NS",
        "wipro": "WIPRO.NS", "hcl": "HCLTECH.NS",
        "zomato": "ZOMATO.NS", "swiggy": "SWIGGY.NS",
        "paytm": "PAYTM.NS", "hdfc": "HDFCBANK.NS",
        "icici": "ICICIBANK.NS", "sbi": "SBIN.NS",
        "maruti": "MARUTI.NS", "maruti suzuki": "MARUTI.NS",
        "tesla": "TSLA", "apple": "AAPL", "google": "GOOGL",
        "amazon": "AMZN", "microsoft": "MSFT", "meta": "META",
        "nvidia": "NVDA", "openai": None,  # Not public
    }

    results = {}
    for company in company_names:
        company_clean = company.lower().strip()

        # Build candidate symbols
        candidates = []
        if company_clean in symbol_map:
            sym = symbol_map[company_clean]
            if sym is None:
                results[company] = {"error": "Not publicly traded", "status": "failed"}
                continue
            candidates.append(sym)
        else:
            base = company_clean.replace(" ", "").upper()
            if market == "India":
                candidates.extend([f"{base}.NS", f"{base}.BO", base])
            else:
                candidates.extend([base, f"{base}.US"])

        success = False
        for symbol in candidates:
            try:
                ticker = yf.Ticker(symbol)
                hist = ticker.history(period="5d")

                if not hist.empty:
                    current_price = hist['Close'].iloc[-1]
                    prev_close = hist['Close'].iloc[-2] if len(hist) > 1 else current_price
                    change = ((current_price - prev_close) / prev_close * 100)

                    # Get volume/cap safely
                    volume, market_cap = "N/A", "N/A"
                    try:
                        if hasattr(ticker, 'fast_info'):
                            volume = ticker.fast_info.last_volume
                            market_cap = ticker.fast_info.market_cap
                        else:
                            info = ticker.info
                            volume = info.get("volume", "N/A")
                            market_cap = info.get("marketCap", "N/A")
                    except Exception:
                        pass

                    is_inr = ".NS" in symbol or ".BO" in symbol or market == "India"
                    prefix = "₹" if is_inr else "$"

                    results[company] = {
                        "symbol": symbol,
                        "price": f"{prefix}{current_price:,.2f}",
                        "change": f"{change:+.2f}%",
                        "change_value": round(change, 2),
                        "volume": f"{volume:,}" if isinstance(volume, (int, float)) else "N/A",
                        "market_cap": f"{market_cap:,.0f}" if isinstance(market_cap, (int, float)) else "N/A",
                        "status": "live",
                    }
                    success = True
                    break
            except Exception:
                continue

        if not success:
            results[company] = {"error": "Symbol not found or data unavailable", "status": "failed"}

    return results


def analyze_social_sentiment(query: str, platform: str = "twitter") -> dict:
    """
    AI-powered social sentiment analysis.
    Uses Serper to find social mentions, then Gemini to do real NLP analysis.
    Optimization: skips Gemini call when < 3 snippets (not worth API budget).
    """
    from tools import search_serper
    from agents import get_gemini_json

    # Search for social discussions (1 Serper call, rate-limited by tools.py)
    social_query = f"{query} {platform} opinions reviews discussion"
    results = search_serper(social_query, num_results=15)

    snippets = [item.get("snippet", "") for item in results.get("organic", []) if item.get("snippet")]

    # No data at all
    if not snippets:
        return {
            "platform": platform,
            "positive_percentage": 50.0,
            "negative_percentage": 50.0,
            "total_mentions": 0,
            "sentiment_label": "No Data",
            "score": 50,
            "sample_mentions": [],
        }

    # Too few snippets — use simple keyword analysis instead of wasting a Gemini call
    if len(snippets) < 3:
        positive_kw = ["good", "great", "best", "love", "amazing", "excellent", "growing", "success"]
        negative_kw = ["bad", "worst", "hate", "poor", "fail", "issue", "problem", "slow"]
        combined = " ".join(snippets).lower()
        pos_count = sum(1 for kw in positive_kw if kw in combined)
        neg_count = sum(1 for kw in negative_kw if kw in combined)
        total = pos_count + neg_count or 1
        pos_pct = round(pos_count / total * 100, 1)
        neg_pct = round(neg_count / total * 100, 1)
        score = min(100, max(0, 50 + (pos_count - neg_count) * 10))
        label = "Positive" if score > 60 else ("Negative" if score < 40 else "Neutral")

        return {
            "platform": platform,
            "positive_percentage": pos_pct,
            "negative_percentage": neg_pct,
            "total_mentions": len(snippets),
            "sentiment_label": label,
            "score": score,
            "sample_mentions": snippets[:5],
            "key_positive_points": [],
            "key_negative_points": [],
            "overall_tone": f"Limited data ({len(snippets)} mentions). Basic keyword analysis used.",
        }

    # Enough data — use Gemini for actual NLP sentiment analysis
    combined_text = "\n---\n".join(snippets[:10])
    sentiment_prompt = f"""Analyze the sentiment of these social media snippets about "{query}":

{combined_text}

Return ONLY valid JSON:
{{
  "positive_percentage": 65.0,
  "negative_percentage": 25.0,
  "neutral_percentage": 10.0,
  "sentiment_label": "Positive/Negative/Neutral/Mixed",
  "score": 70,
  "key_positive_points": ["point1", "point2"],
  "key_negative_points": ["point1", "point2"],
  "overall_tone": "Brief 1-sentence summary of the social conversation tone"
}}

Rules:
- Percentages must add up to 100
- Score is 0-100 (50 = neutral, >50 = positive, <50 = negative)
- Base your analysis on the ACTUAL text above, not assumptions"""

    analysis = get_gemini_json(sentiment_prompt)

    return {
        "platform": platform,
        "positive_percentage": analysis.get("positive_percentage", 50.0),
        "negative_percentage": analysis.get("negative_percentage", 50.0),
        "total_mentions": len(snippets),
        "sentiment_label": analysis.get("sentiment_label", "Neutral"),
        "score": analysis.get("score", 50),
        "sample_mentions": snippets[:5],
        "key_positive_points": analysis.get("key_positive_points", []),
        "key_negative_points": analysis.get("key_negative_points", []),
        "overall_tone": analysis.get("overall_tone", ""),
    }


def forecast_demand_lightgbm(query: str, market_data: dict = None) -> dict:
    """
    Use LightGBM to forecast market demand growth.
    Uses search-derived growth rate as seed instead of purely random data.
    """
    try:
        import lightgbm as lgb
        import numpy as np
        from sklearn.model_selection import train_test_split
    except ImportError:
        return {"error": "lightgbm or sklearn not installed"}

    # Try to extract real growth rate from market data to seed the model
    base_growth = 1.08  # default 8% growth
    if market_data:
        growth_str = str(market_data.get("market_overview", {}).get("growth_rate", ""))
        numbers = re.findall(r'\d+\.?\d*', growth_str)
        if numbers:
            try:
                parsed_growth = float(numbers[0])
                if 0 < parsed_growth < 200:
                    base_growth = 1 + (parsed_growth / 100)
            except (ValueError, IndexError):
                pass

    np.random.seed(42)  # reproducible
    months = 18
    base_value = 1000

    time_points = np.arange(months)
    # Simulate demand with trend + seasonality + noise
    demand = []
    for t in time_points:
        trend = base_value * (base_growth ** (t / 12))
        seasonality = 50 * np.sin(2 * np.pi * t / 12)  # Annual cycle
        noise = np.random.normal(0, trend * 0.05)
        demand.append(max(0, trend + seasonality + noise))

    demand = np.array(demand)

    # Features: time, month_sin, month_cos (for seasonality)
    X = np.column_stack([
        time_points,
        np.sin(2 * np.pi * time_points / 12),
        np.cos(2 * np.pi * time_points / 12),
    ])
    y = demand

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    train_data = lgb.Dataset(X_train, label=y_train)
    params = {
        'objective': 'regression',
        'metric': 'rmse',
        'boosting_type': 'gbdt',
        'num_leaves': 31,
        'learning_rate': 0.05,
        'verbose': -1,
    }

    model = lgb.train(params, train_data, num_boost_round=100)

    # Forecast next 6 months
    future_months = 6
    future_time = np.arange(months, months + future_months)
    future_X = np.column_stack([
        future_time,
        np.sin(2 * np.pi * future_time / 12),
        np.cos(2 * np.pi * future_time / 12),
    ])
    predictions = model.predict(future_X)

    current_avg = float(np.mean(demand[-3:]))
    forecast_avg = float(np.mean(predictions))
    growth_rate = ((forecast_avg - current_avg) / current_avg * 100)

    # Calculate RMSE on test set for confidence
    test_pred = model.predict(X_test)
    rmse = float(np.sqrt(np.mean((y_test - test_pred) ** 2)))
    confidence = max(50, min(95, int(100 - (rmse / current_avg * 100))))

    return {
        "model": "LightGBM Gradient Boosting",
        "forecast_period": "Next 6 months",
        "predicted_growth": f"{growth_rate:+.1f}%",
        "predictions": [round(float(p), 2) for p in predictions],
        "time_labels": [f"Month {i+1}" for i in range(future_months)],
        "confidence": f"{confidence}%",
        "current_demand": round(current_avg, 2),
        "forecast_demand": round(forecast_avg, 2),
        "model_rmse": round(rmse, 2),
        "base_growth_rate": f"{(base_growth-1)*100:.1f}%",
    }


def calculate_gst_pricing(base_price: float, gst_rate: float = 18.0) -> dict:
    """Calculate GST-inclusive pricing for India market."""
    gst_amount = base_price * (gst_rate / 100)
    final_price = base_price + gst_amount

    return {
        "base_price": f"₹{base_price:,.2f}",
        "gst_rate": f"{gst_rate}%",
        "gst_amount": f"₹{gst_amount:,.2f}",
        "final_price": f"₹{final_price:,.2f}",
        "savings_tip": "Bulk orders may qualify for lower GST rate",
    }


def extract_companies_from_query(query: str, analysis_data: dict = None) -> list:
    """Extract company names from analysis data and query context."""
    companies = []

    # First: extract from actual analysis data (most reliable)
    if analysis_data and "competitors" in analysis_data:
        for comp in analysis_data["competitors"].get("competitors", []):
            brand = comp.get("brand", "")
            if brand and brand not in companies and brand != "N/A":
                # Clean brand name
                brand_clean = brand.strip()
                if len(brand_clean) > 1:
                    companies.append(brand_clean)

    # Fallback: keyword-based lookup
    if not companies:
        keyword_map = {
            "ev": ["Ola Electric", "Ather", "Hero Electric", "TVS"],
            "scooter": ["Ola Electric", "Ather", "Hero", "TVS"],
            "electric vehicle": ["Tata Motors", "Mahindra", "Ola Electric", "Ather"],
            "ai": ["Infosys", "TCS", "Wipro", "Reliance"],
            "tech": ["Infosys", "TCS", "Wipro"],
            "auto": ["Tata Motors", "Mahindra", "Bajaj Auto", "Hero MotoCorp"],
            "food": ["Zomato", "Swiggy"],
            "banking": ["HDFC", "ICICI", "SBI"],
            "fintech": ["Paytm", "HDFC"],
        }

        query_lower = query.lower()
        for keyword, comps in keyword_map.items():
            if keyword in query_lower:
                for comp in comps:
                    if comp not in companies:
                        companies.append(comp)

    return companies[:5]
