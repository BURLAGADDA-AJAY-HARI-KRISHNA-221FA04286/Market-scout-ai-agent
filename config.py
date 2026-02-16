"""
Configuration module for Market Scout Agent v3.1 — INDUSTRY GRADE.
Loads environment variables and defines global settings.
Updated: Feb 2026 — Gemini 2.5 Flash (latest stable), proper rate limits.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
SERP_API_KEY = os.getenv("SERP_API_KEY", "")
NEWSAPI_KEY = os.getenv("NEWSAPI_KEY", "")
ALPHA_VANTAGE_KEY = os.getenv("ALPHA_VANTAGE_KEY", "")

# ─────────────────────────────────────────────────────────────────────────────
# Model Configuration — UPDATED Feb 2026
# ─────────────────────────────────────────────────────────────────────────────
# Gemini 2.5 Flash (GA June 2025, updated Sep 2025) — best speed/quality ratio
# gemini-2.0-flash is DEPRECATED (sunset: March 31, 2026).
# gemini-2.5-flash-lite is 1,000 RPD free tier — ideal fallback.
GEMINI_MODEL = "gemini-2.5-flash"
GEMINI_FALLBACK_MODEL = "gemini-2.5-flash-lite"
GEMINI_TEMPERATURE = 0.4          # Lower for more deterministic market data
GEMINI_ANALYSIS_TEMP = 0.2        # Even lower for numerical analysis
GEMINI_CREATIVE_TEMP = 0.6        # Slightly higher for strategy / summaries

# ─────────────────────────────────────────────────────────────────────────────
# Rate Limiting — Gemini API Free Tier (as of Dec 2025)
# ─────────────────────────────────────────────────────────────────────────────
#   gemini-2.5-flash:      15 RPM,   250 RPD, 250K TPM
#   gemini-2.5-flash-lite: 15 RPM, 1,000 RPD, 250K TPM
#   gemini-2.5-pro:         5 RPM,   100 RPD, 250K TPM
# ─────────────────────────────────────────────────────────────────────────────
GEMINI_RPM_LIMIT = 14             # Stay 1 below hard limit for safety
GEMINI_RPD_LIMIT = 240            # Stay 10 below hard limit
GEMINI_MIN_INTERVAL = 60 / GEMINI_RPM_LIMIT  # ~4.3s between calls

# Retry / Resilience
GEMINI_MAX_RETRIES = 3
GEMINI_RETRY_DELAY = 4            # seconds — base delay (grows exponentially)
GEMINI_RATE_LIMIT_DELAY = 15      # seconds — wait after 429 / ResourceExhausted
API_TIMEOUT = 20                  # seconds for external API calls

# Serper API Rate Limiting
SERPER_DELAY = 0.5                # seconds between Serper calls

# Agent Configuration
AGENT_VERBOSE = True
MAX_SERPER_RESULTS = 15           # Increased for richer data
MAX_NEWS_ARTICLES = 25            # Increased coverage

# App Configuration
APP_TITLE = "Market Scout Agent"
APP_ICON = "🔍"
APP_VERSION = "v3.1"
APP_DESCRIPTION = "AI-powered market research in 3 clicks"

# Output Configuration
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Location Options
LOCATIONS = ["India", "Global", "USA", "Europe", "Southeast Asia", "Middle East", "Custom"]

# Timeframe Options
TIMEFRAMES = ["Latest", "2026", "2025", "YTD", "Last 6 months", "Last 1 year", "Last 3 years"]

# Currency mapping
CURRENCY_MAP = {
    "India": "₹",
    "USA": "$",
    "Europe": "€",
    "Global": "$",
    "Southeast Asia": "$",
    "Middle East": "$",
    "Custom": "$",
}
