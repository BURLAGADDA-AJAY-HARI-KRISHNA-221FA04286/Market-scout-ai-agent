"""
Market Scout Agent v3.1 — INDUSTRY-GRADE Agent Definitions.

Three-agent pipeline:  Researcher → Analyst → Reporter
Key improvements over v3.0:
  • Migrated from deprecated google-generativeai to google-genai (new unified SDK)
  • Uses Gemini 2.5 Flash (latest stable GA model)
  • Built-in rate limiter (respects free-tier 15 RPM / 250 RPD)
  • Automatic model fallback to gemini-2.5-flash-lite on quota exhaustion
  • Exponential backoff with jitter for 429/ResourceExhausted errors
  • Two-step Gemini analysis (market + strategy) instead of one massive prompt
  • Structured JSON output with EXPLICIT grounding instructions
  • Retry / self-heal on JSON parse failures
  • Data-quality aware prompts that cite actual search snippets
  • Separate temperature configs for analytical vs. creative tasks
"""
import json
import time
import re
import random
import threading
# NEW unified SDK (replaces deprecated google-generativeai)
from google import genai
from google.genai import types

from config import (
    GOOGLE_API_KEY, GEMINI_MODEL, GEMINI_FALLBACK_MODEL,
    GEMINI_TEMPERATURE, GEMINI_ANALYSIS_TEMP, GEMINI_CREATIVE_TEMP,
    GEMINI_MAX_RETRIES, GEMINI_RETRY_DELAY, GEMINI_RATE_LIMIT_DELAY,
    GEMINI_MIN_INTERVAL, GEMINI_RPM_LIMIT, GEMINI_RPD_LIMIT,
    CURRENCY_MAP,
)
from tools import (
    aggregate_search_data,
    format_serper_results,
    format_news_results,
    score_data_quality,
)
# Strategy/gaps/scenarios modules available but disabled for now
# from strategy_generator import generate_business_strategy
# from market_gap_detector import detect_market_gaps
# from scenario_simulator import simulate_scenarios

# Initialize Gemini client (new SDK)
_client = genai.Client(api_key=GOOGLE_API_KEY)


# ---------------------------------------------------------------------------
# RATE LIMITER — Thread-safe, respects RPM & RPD limits
# ---------------------------------------------------------------------------
class GeminiRateLimiter:
    """
    Thread-safe rate limiter for Gemini API.
    Enforces:
      - Minimum interval between calls (RPM compliance)
      - Daily request counter (RPD compliance)
      - Automatic fallback to lighter model when approaching limits
    """

    def __init__(self):
        self._lock = threading.Lock()
        self._last_call_time = 0.0
        self._daily_count = 0
        self._daily_reset_time = time.time()
        self._min_interval = GEMINI_MIN_INTERVAL
        self._rpm_limit = GEMINI_RPM_LIMIT
        self._rpd_limit = GEMINI_RPD_LIMIT
        self._call_timestamps = []  # rolling window for RPM

    def wait_if_needed(self) -> str:
        """
        Block until it's safe to make a Gemini API call.
        Returns the model to use (may downgrade to fallback if nearing limits).
        """
        with self._lock:
            now = time.time()

            # Reset daily counter at midnight (or after 24 hours)
            if now - self._daily_reset_time > 86400:
                self._daily_count = 0
                self._daily_reset_time = now

            # Clean up RPM window (only keep timestamps from last 60s)
            cutoff = now - 60
            self._call_timestamps = [t for t in self._call_timestamps if t > cutoff]

            # Enforce minimum interval
            elapsed = now - self._last_call_time
            if elapsed < self._min_interval:
                wait = self._min_interval - elapsed
                time.sleep(wait)

            # Enforce RPM: if at limit, wait until oldest call falls out of window
            if len(self._call_timestamps) >= self._rpm_limit:
                oldest = self._call_timestamps[0]
                wait_until = oldest + 60.0
                sleep_time = max(0, wait_until - time.time())
                if sleep_time > 0:
                    time.sleep(sleep_time)

            # Record this call
            call_time = time.time()
            self._last_call_time = call_time
            self._call_timestamps.append(call_time)
            self._daily_count += 1

            # Choose model: if we've used >80% of daily quota, switch to fallback
            if self._daily_count > self._rpd_limit * 0.8:
                return GEMINI_FALLBACK_MODEL
            return GEMINI_MODEL

    @property
    def calls_remaining(self) -> int:
        with self._lock:
            now = time.time()
            if now - self._daily_reset_time > 86400:
                return self._rpd_limit
            return max(0, self._rpd_limit - self._daily_count)

    @property
    def calls_today(self) -> int:
        with self._lock:
            return self._daily_count


# Singleton rate limiter instance
_rate_limiter = GeminiRateLimiter()


def get_rate_limiter() -> GeminiRateLimiter:
    """Get the global rate limiter instance (for UI display)."""
    return _rate_limiter


# ---------------------------------------------------------------------------
# ERROR CLASSIFICATION
# ---------------------------------------------------------------------------
def _is_rate_limit_error(error: Exception) -> bool:
    """Check if an error is a rate limit / quota exhaustion error."""
    err_str = str(error).lower()
    return any(keyword in err_str for keyword in [
        "429", "resource_exhausted", "rate limit", "quota",
        "too many requests", "resourceexhausted",
    ])


def _is_model_not_found_error(error: Exception) -> bool:
    """Check if model identifier is invalid (need to try fallback)."""
    err_str = str(error).lower()
    return any(keyword in err_str for keyword in [
        "404", "not found", "model not found", "invalid model",
    ])


# ---------------------------------------------------------------------------
# GEMINI HELPER  (with rate limiting + retry + fallback + self-heal)
# ---------------------------------------------------------------------------
def get_gemini_response(prompt: str, temperature: float = GEMINI_TEMPERATURE) -> str:
    """
    Get a response from Gemini with rate limiting, retries, and auto-fallback.
    Uses the new google-genai unified SDK.

    Flow:
      1. Rate limiter decides which model to use and enforces RPM/RPD
      2. Try primary model → on rate limit, wait and retry
      3. On model-not-found or persistent failure, fall back to lite model
      4. Exponential backoff with jitter for transient errors
    """
    last_err = None
    used_fallback = False

    for attempt in range(GEMINI_MAX_RETRIES):
        try:
            # Rate limiter decides model and enforces pacing
            model_name = _rate_limiter.wait_if_needed()
            if used_fallback:
                model_name = GEMINI_FALLBACK_MODEL

            # New SDK: client.models.generate_content()
            config = types.GenerateContentConfig(temperature=temperature)
            response = _client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=config,
            )

            # Validate response
            if response and response.text:
                return response.text
            else:
                raise ValueError("Empty response from Gemini")

        except Exception as e:
            last_err = e

            if _is_rate_limit_error(e):
                # Rate limited — wait longer and maybe switch to fallback
                wait = GEMINI_RATE_LIMIT_DELAY * (attempt + 1)
                time.sleep(wait)
                if attempt >= 1:
                    used_fallback = True
                continue

            if _is_model_not_found_error(e):
                # Model doesn't exist — switch to fallback immediately
                used_fallback = True
                continue

            # Generic error — exponential backoff with jitter
            if attempt < GEMINI_MAX_RETRIES - 1:
                jitter = random.uniform(0, 1)
                wait = GEMINI_RETRY_DELAY * (2 ** attempt) + jitter
                time.sleep(wait)

    return f"Error generating response after {GEMINI_MAX_RETRIES} attempts: {str(last_err)}"


def _sanitize_nulls(obj):
    """
    Recursively replace all None values in a JSON-like structure.
    This fixes the root cause of NoneType errors: Gemini returns null for
    fields like {"score": null}, and Python's dict.get("score", 50) returns
    None (not 50) because the key EXISTS with value None.

    Rules:
      - None string fields → ""
      - None numeric fields → 0
      - None list fields → []
      - None dict fields → {}
      - None at top level → "" (safe default)
    """
    if obj is None:
        return ""
    if isinstance(obj, dict):
        cleaned = {}
        for k, v in obj.items():
            if v is None:
                # Infer type from key name for smarter defaults
                kl = k.lower()
                if any(word in kl for word in ["score", "percentage", "share", "rank", "confidence", "count", "mentions", "value", "rating"]):
                    cleaned[k] = 0
                elif any(word in kl for word in ["list", "themes", "steps", "features", "channels", "drivers", "risks", "segments", "competitors", "opportunities", "scenarios", "gaps"]):
                    cleaned[k] = []
                else:
                    cleaned[k] = ""
            else:
                cleaned[k] = _sanitize_nulls(v)
        return cleaned
    if isinstance(obj, list):
        return [_sanitize_nulls(item) for item in obj]
    return obj


def get_gemini_json(prompt: str, temperature: float = GEMINI_ANALYSIS_TEMP) -> dict:
    """
    Get a JSON response from Gemini with automatic self-heal.
    If the first response fails to parse, sends a correction prompt.
    All None values are sanitized before returning.
    """
    raw = get_gemini_response(prompt, temperature)

    # Check if it's an error message
    if raw.startswith("Error generating response"):
        return {}

    parsed = _parse_json_response(raw)
    if parsed is not None:
        return _sanitize_nulls(parsed)

    # Self-heal: ask Gemini to fix its own JSON
    fix_prompt = (
        "Your previous response was not valid JSON.  Here it is:\n\n"
        f"{raw[:3000]}\n\n"
        "Please output ONLY valid JSON (no markdown, no extra text). "
        "Fix any syntax errors and return the corrected JSON object."
    )
    raw2 = get_gemini_response(fix_prompt, temperature)
    parsed2 = _parse_json_response(raw2)
    if parsed2 is not None:
        return _sanitize_nulls(parsed2)

    # Last resort: return empty dict
    return {}


# ---------------------------------------------------------------------------
# API KEY VALIDATION
# ---------------------------------------------------------------------------
def validate_api_keys() -> dict:
    """Validate that essential API keys are configured and working."""
    results = {}

    if GOOGLE_API_KEY:
        try:
            config = types.GenerateContentConfig(
                temperature=0,
                max_output_tokens=5,
            )
            response = _client.models.generate_content(
                model=GEMINI_MODEL,
                contents="Say 'ok'",
                config=config,
            )
            if response and response.text:
                results["gemini"] = {"status": "ok", "model": GEMINI_MODEL}
            else:
                results["gemini"] = {"status": "error", "message": "Empty response"}
        except Exception as e:
            err_str = str(e)
            if _is_model_not_found_error(e):
                try:
                    response = _client.models.generate_content(
                        model=GEMINI_FALLBACK_MODEL,
                        contents="Say 'ok'",
                        config=types.GenerateContentConfig(
                            temperature=0, max_output_tokens=5
                        ),
                    )
                    results["gemini"] = {
                        "status": "ok",
                        "model": GEMINI_FALLBACK_MODEL,
                        "note": "Primary model unavailable, using fallback",
                    }
                except Exception as e2:
                    results["gemini"] = {"status": "error", "message": str(e2)[:100]}
            else:
                results["gemini"] = {"status": "error", "message": err_str[:100]}
    else:
        results["gemini"] = {"status": "missing", "message": "GOOGLE_API_KEY not set"}

    return results


# ---------------------------------------------------------------------------
# RESEARCHER AGENT
# ---------------------------------------------------------------------------
def researcher_agent(query: str, location: str, timeframe: str,
                     log_callback=None) -> dict:
    """
    Researcher Agent: Collects raw market data from multiple sources.
    Returns structured research data for the Analyst.
    """
    if log_callback:
        log_callback("🔍 Researcher Agent activated...")
        log_callback(f"   Query: '{query}' | Location: {location} | Timeframe: {timeframe}")
        log_callback("   📡 Searching multiple APIs for market data...")

    raw_data = aggregate_search_data(query, location)

    # Score data quality
    quality = score_data_quality(raw_data)

    if log_callback:
        sc = quality["source_counts"]
        log_callback(
            f"   ✅ Data collected — Web: {sc['web']}, Competitors: {sc['competitor']}, "
            f"News: {sc['news']}, Pricing: {sc['pricing']}  "
            f"(Quality: {quality['overall']}/100)"
        )
        log_callback("   📝 Formatting data for Analyst agent...")

    formatted_web = format_serper_results(raw_data.get("web_results", {}))
    formatted_competitors = format_serper_results(raw_data.get("competitor_results", {}))
    formatted_pricing = format_serper_results(raw_data.get("pricing_results", {}))
    formatted_news = format_news_results(raw_data.get("news_results", {}))
    formatted_serper_news = format_serper_results(raw_data.get("serper_news", {}))

    research_data = {
        "query": query,
        "location": location,
        "timeframe": timeframe,
        "web_data": formatted_web,
        "competitor_data": formatted_competitors,
        "pricing_data": formatted_pricing,
        "news_data": formatted_news,
        "supplementary_news": formatted_serper_news,
        "raw_data": raw_data,
        "data_quality": quality,
    }

    if log_callback:
        log_callback("   ✅ Research phase complete. Passing to Analyst...")
        log_callback(f"   📊 API budget: {_rate_limiter.calls_remaining} Gemini calls remaining today")

    return research_data


# ---------------------------------------------------------------------------
# ANALYST AGENT  — TWO focused Gemini calls (better quality than one mega-call)
# ---------------------------------------------------------------------------
def analyst_agent(research_data: dict, log_callback=None) -> dict:
    """
    Analyst Agent: Uses TWO focused Gemini calls for higher quality analysis.
    Call 1 → Market overview, competitors, pricing (data-heavy)
    Call 2 → Sentiment, opportunities (insight-heavy)
    """
    if log_callback:
        log_callback("📊 Analyst Agent activated (INDUSTRY MODE)...")
        log_callback("   ⚡ Using 2-step focused Gemini analysis for accuracy...")
        log_callback(f"   🤖 Model: {GEMINI_MODEL} (via google-genai SDK)")

    query = research_data["query"]
    location = research_data["location"]
    timeframe = research_data["timeframe"]
    currency = CURRENCY_MAP.get(location, "$")

    # ----------------------------------------------------------------
    # CALL 1: Market + Competitors + Pricing  (data-grounded)
    # ----------------------------------------------------------------
    call1_prompt = f"""You are a senior market research analyst at McKinsey.
Analyze the following REAL search data about "{query}" in {location} ({timeframe}).

CRITICAL RULES:
1. Use ONLY data from the sources below. Do NOT hallucinate numbers.
2. If exact data is unavailable, provide reasonable estimates clearly marked as "Est."
3. Use {currency} for all monetary values.
4. Competitor names MUST come from the search results, not invented.
5. Market share percentages across all competitors should NOT exceed 100% total.

━━━ WEB & MARKET DATA ━━━
{research_data['web_data'][:3500]}

━━━ COMPETITOR DATA ━━━
{research_data['competitor_data'][:3500]}

━━━ PRICING DATA ━━━
{research_data['pricing_data'][:3000]}

Return ONLY valid JSON (no markdown fences, no explanation):
{{
  "market_overview": {{
    "market_size": "{currency}XX [Cr/Bn/Mn]",
    "growth_rate": "+XX% CAGR",
    "growth_period": "{timeframe}",
    "tam": "Total Addressable Market value",
    "sam": "Serviceable Addressable Market value",
    "som": "Serviceable Obtainable Market value",
    "key_drivers": ["driver1", "driver2", "driver3"],
    "key_risks": ["risk1", "risk2", "risk3"],
    "market_summary": "2-3 sentence factual summary citing specific data points from sources"
  }},
  "competitors": {{
    "competitors": [
      {{"rank":1, "brand":"REAL brand from search", "market_share":"XX%", "strengths":"Specific", "weaknesses":"Specific", "pricing":"Price range", "revenue":"Revenue if available"}},
      {{"rank":2, "brand":"REAL brand from search", "market_share":"XX%", "strengths":"Specific", "weaknesses":"Specific", "pricing":"Price range", "revenue":"Revenue if available"}},
      {{"rank":3, "brand":"REAL brand from search", "market_share":"XX%", "strengths":"Specific", "weaknesses":"Specific", "pricing":"Price range", "revenue":"Revenue if available"}},
      {{"rank":4, "brand":"REAL brand from search", "market_share":"XX%", "strengths":"Specific", "weaknesses":"Specific", "pricing":"Price range", "revenue":"Revenue if available"}},
      {{"rank":5, "brand":"REAL brand from search", "market_share":"XX%", "strengths":"Specific", "weaknesses":"Specific", "pricing":"Price range", "revenue":"Revenue if available"}}
    ]
  }},
  "pricing": {{
    "price_range_low": "{currency}XX",
    "price_range_high": "{currency}XX",
    "average_price": "{currency}XX",
    "recommended_entry_price": "{currency}XX",
    "discount_percentage": "XX%",
    "price_segments": [
      {{"segment":"Budget", "range":"{currency}XX-XX", "share":"XX%"}},
      {{"segment":"Mid-Range", "range":"{currency}XX-XX", "share":"XX%"}},
      {{"segment":"Premium", "range":"{currency}XX-XX", "share":"XX%"}}
    ],
    "pricing_insight": "Specific pricing strategy recommendation based on data"
  }}
}}"""

    if log_callback:
        log_callback("   📊 Step 1/2: Analyzing market, competitors & pricing...")

    call1_data = get_gemini_json(call1_prompt, temperature=GEMINI_ANALYSIS_TEMP)

    market_data = call1_data.get("market_overview", {})
    competitor_data = call1_data.get("competitors", {})
    pricing_data = call1_data.get("pricing", {})

    if log_callback:
        brands = [c.get("brand", "?") for c in competitor_data.get("competitors", [])[:3]]
        log_callback(f"   ✅ Found competitors: {', '.join(brands)}")
        log_callback(f"   ✅ Market size: {market_data.get('market_size', 'analyzing...')}")

    # ----------------------------------------------------------------
    # CALL 2: Sentiment + Opportunities  (insight-heavy)
    # ----------------------------------------------------------------
    call2_prompt = f"""You are a sentiment analyst and opportunity scout for "{query}" in {location}.

Analyze the following news & social data to determine market sentiment and opportunities.

RULES:
1. Sentiment scores must be grounded in actual article tone from below.
2. Opportunities should be specific, actionable, and tied to real market gaps.
3. All scores are 0-100.

━━━ NEWS DATA ━━━
{research_data['news_data'][:3000]}

━━━ SUPPLEMENTARY NEWS ━━━
{research_data['supplementary_news'][:2000]}

━━━ COMPETITOR CONTEXT ━━━
Top competitors found: {json.dumps([c.get("brand","") for c in competitor_data.get("competitors", [])[:5]])}

Return ONLY valid JSON:
{{
  "sentiment": {{
    "overall_score": 75,
    "news_score": 80,
    "social_score": 70,
    "review_score": 4.0,
    "sentiment_label": "Positive/Negative/Neutral/Mixed",
    "top_positive_themes": [
      {{"theme":"Theme1", "percentage":40, "description":"Why positive based on articles"}},
      {{"theme":"Theme2", "percentage":30, "description":"Why positive based on articles"}},
      {{"theme":"Theme3", "percentage":20, "description":"Why positive based on articles"}}
    ],
    "top_negative_themes": [
      {{"theme":"Theme1", "percentage":35, "description":"Why negative based on articles"}},
      {{"theme":"Theme2", "percentage":25, "description":"Why negative based on articles"}},
      {{"theme":"Theme3", "percentage":15, "description":"Why negative based on articles"}}
    ],
    "sentiment_summary": "2-3 sentences summarizing actual sentiment from the articles above"
  }},
  "opportunities": {{
    "opportunities": [
      {{"title":"Specific opportunity", "confidence":85, "gap":"What gap this addresses", "potential_revenue":"Est. {currency}XX", "next_steps":"Concrete first action", "description":"2-3 sentences with specifics"}},
      {{"title":"Specific opportunity", "confidence":75, "gap":"What gap this addresses", "potential_revenue":"Est. {currency}XX", "next_steps":"Concrete first action", "description":"2-3 sentences with specifics"}},
      {{"title":"Specific opportunity", "confidence":65, "gap":"What gap this addresses", "potential_revenue":"Est. {currency}XX", "next_steps":"Concrete first action", "description":"2-3 sentences with specifics"}}
    ]
  }}
}}"""

    if log_callback:
        log_callback("   🧠 Step 2/2: Analyzing sentiment & opportunities...")

    call2_data = get_gemini_json(call2_prompt, temperature=GEMINI_ANALYSIS_TEMP)

    sentiment_data = call2_data.get("sentiment", {})
    opportunity_data = call2_data.get("opportunities", {})

    if log_callback:
        label = sentiment_data.get("sentiment_label", "analyzing...")
        score = sentiment_data.get("overall_score", "?")
        opps = len(opportunity_data.get("opportunities", []))
        log_callback(f"   ✅ Sentiment: {label} ({score}/100)")
        log_callback(f"   ✅ Found {opps} market opportunities")

    # ---- Fallback defaults ----
    if not market_data:
        market_data = _default_market(timeframe)
    if not competitor_data or not competitor_data.get("competitors"):
        competitor_data = _default_competitors()
    if not pricing_data:
        pricing_data = _default_pricing(currency)
    if not sentiment_data:
        sentiment_data = _default_sentiment()
    if not opportunity_data or not opportunity_data.get("opportunities"):
        opportunity_data = _default_opportunities(currency)

    return {
        "market_overview": market_data,
        "competitors": competitor_data,
        "pricing": pricing_data,
        "sentiment": sentiment_data,
        "opportunities": opportunity_data,
        "query": query,
        "location": location,
        "timeframe": timeframe,
        "data_quality": research_data.get("data_quality", {}),
    }


# ---------------------------------------------------------------------------
# REPORTER AGENT
# ---------------------------------------------------------------------------
def reporter_agent(analysis_data: dict, log_callback=None) -> dict:
    """Reporter Agent: Generates data-grounded executive summary."""
    if log_callback:
        log_callback("📝 Reporter Agent activated...")
        log_callback("   ✍️ Generating executive summary...")

    query = analysis_data["query"]
    location = analysis_data["location"]
    currency = CURRENCY_MAP.get(location, "$")

    # Build a compact context from analysis
    market = analysis_data.get("market_overview", {})
    top_comps = analysis_data.get("competitors", {}).get("competitors", [])[:3]
    sentiment = analysis_data.get("sentiment", {})
    opps = analysis_data.get("opportunities", {}).get("opportunities", [])[:2]

    summary_prompt = f"""You are a senior market research consultant writing for C-suite executives.

Write a PROFESSIONAL 4-paragraph executive summary for "{query}" in {location}.

USE THESE VERIFIED FINDINGS (do not add data not present here):
• Market Size: {market.get('market_size', 'N/A')}
• Growth Rate: {market.get('growth_rate', 'N/A')}
• Key Drivers: {', '.join(market.get('key_drivers', []))}
• Key Risks: {', '.join(market.get('key_risks', []))}
• Top Competitor: {top_comps[0].get('brand', 'N/A') if top_comps else 'N/A'} ({top_comps[0].get('market_share', 'N/A') if top_comps else 'N/A'})
• Sentiment: {sentiment.get('sentiment_label', 'N/A')} ({sentiment.get('overall_score', 'N/A')}/100)
• Top Opportunity: {opps[0].get('title', 'N/A') if opps else 'N/A'}

FORMAT:
Paragraph 1: Market landscape & size (use {currency} figures)
Paragraph 2: Competitive dynamics & key players
Paragraph 3: Sentiment & consumer perception
Paragraph 4: Opportunities & strategic recommendations

RULES:
- Be specific with numbers, cite the data above
- Use professional, concise language
- Bold key figures with **
- No bullet points, flowing prose only"""

    executive_summary = get_gemini_response(summary_prompt, GEMINI_CREATIVE_TEMP)

    if log_callback:
        log_callback("   ✅ Executive summary generated!")

    report = {
        "executive_summary": executive_summary,
        "market_overview": analysis_data.get("market_overview", {}),
        "competitors": analysis_data.get("competitors", {}),
        "pricing": analysis_data.get("pricing", {}),
        "sentiment": analysis_data.get("sentiment", {}),
        "opportunities": analysis_data.get("opportunities", {}),
        "data_quality": analysis_data.get("data_quality", {}),
        "metadata": {
            "query": query,
            "location": location,
            "timeframe": analysis_data.get("timeframe", "Latest"),
            "generated_by": f"Market Scout Agent {_version()}",
            "model": GEMINI_MODEL,
            "sdk": "google-genai (unified SDK)",
            "fallback_model": GEMINI_FALLBACK_MODEL,
            "api_calls": f"{_rate_limiter.calls_today} Gemini calls used today",
            "calls_remaining": _rate_limiter.calls_remaining,
        },
    }

    return report


# ---------------------------------------------------------------------------
# FULL PIPELINE
# ---------------------------------------------------------------------------
def run_full_pipeline(query: str, location: str, timeframe: str,
                      log_callback=None, progress_callback=None) -> dict:
    """Run the complete pipeline: Research → Analyze → Report → Strategy."""
    if progress_callback:
        progress_callback(5)

    if log_callback:
        log_callback("=" * 55)
        log_callback(f"🚀 MARKET SCOUT AGENT {_version()} — INDUSTRY GRADE")
        log_callback(f"   🤖 Primary Model: {GEMINI_MODEL}")
        log_callback(f"   🔄 Fallback Model: {GEMINI_FALLBACK_MODEL}")
        log_callback(f"   📦 SDK: google-genai (unified)")
        log_callback(f"   📊 API Budget: {_rate_limiter.calls_remaining} Gemini calls remaining today")
        log_callback("=" * 55)

    if progress_callback:
        progress_callback(10)

    # Step 1: Research
    research_data = researcher_agent(query, location, timeframe, log_callback)

    if progress_callback:
        progress_callback(30)

    # Step 2: Analyse
    analysis_data = analyst_agent(research_data, log_callback)

    if progress_callback:
        progress_callback(65)

    # Step 3: Report
    report = reporter_agent(analysis_data, log_callback)

    if progress_callback:
        progress_callback(75)

    # Step 4: Complete
    if progress_callback:
        progress_callback(95)

    if log_callback:
        log_callback("=" * 55)
        log_callback(f"✅ PIPELINE COMPLETE — Full Strategic Analysis Ready!")
        log_callback(f"   📊 Total Gemini calls used: {_rate_limiter.calls_today} | Remaining: {_rate_limiter.calls_remaining}")
        log_callback("=" * 55)

    if progress_callback:
        progress_callback(100)

    return report


# ---------------------------------------------------------------------------
# HELPERS
# ---------------------------------------------------------------------------
def _version():
    from config import APP_VERSION
    return APP_VERSION


def _parse_json_response(text: str):
    """Parse JSON from Gemini response, handling markdown fences."""
    if not text:
        return None
    cleaned = text.strip()
    # Strip markdown code fences
    if cleaned.startswith("```json"):
        cleaned = cleaned[7:]
    elif cleaned.startswith("```"):
        cleaned = cleaned[3:]
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]
    cleaned = cleaned.strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Try to extract JSON from mixed text
        match = re.search(r'\{[\s\S]+\}', cleaned)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass
    return None


# ---------------------------------------------------------------------------
# DEFAULT FALLBACKS  (only used if Gemini completely fails)
# ---------------------------------------------------------------------------
def _default_market(timeframe):
    return {
        "market_size": "Data unavailable — retry recommended",
        "growth_rate": "N/A",
        "growth_period": timeframe,
        "tam": "N/A", "sam": "N/A", "som": "N/A",
        "key_drivers": ["Growing demand", "Digital adoption", "Policy support"],
        "key_risks": ["Competition intensity", "Regulatory changes", "Economic uncertainty"],
        "market_summary": "Insufficient data collected. Please refine your query and try again."
    }

def _default_competitors():
    return {"competitors": [
        {"rank": i+1, "brand": f"Competitor {i+1}", "market_share": "N/A",
         "strengths": "N/A", "weaknesses": "N/A", "pricing": "N/A", "revenue": "N/A"}
        for i in range(5)
    ]}

def _default_pricing(currency="₹"):
    return {
        "price_range_low": "N/A", "price_range_high": "N/A",
        "average_price": "N/A", "recommended_entry_price": "N/A",
        "discount_percentage": "N/A",
        "price_segments": [
            {"segment": "Budget", "range": "N/A", "share": "33%"},
            {"segment": "Mid-Range", "range": "N/A", "share": "45%"},
            {"segment": "Premium", "range": "N/A", "share": "22%"},
        ],
        "pricing_insight": "Insufficient pricing data. Refine search query."
    }

def _default_sentiment():
    return {
        "overall_score": 50, "news_score": 50, "social_score": 50,
        "review_score": 3.0, "sentiment_label": "Insufficient Data",
        "top_positive_themes": [{"theme": "N/A", "percentage": 0, "description": "No data"}],
        "top_negative_themes": [{"theme": "N/A", "percentage": 0, "description": "No data"}],
        "sentiment_summary": "Not enough data to determine sentiment."
    }

def _default_opportunities(currency="₹"):
    return {"opportunities": [
        {"title": "Further Research Needed", "confidence": 30,
         "gap": "Insufficient data", "potential_revenue": "N/A",
         "next_steps": "Refine query and re-run analysis",
         "description": "Not enough data was collected to identify specific opportunities."}
    ]}
