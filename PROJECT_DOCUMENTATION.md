# Market Scout Agent v3.1 — Industry-Grade Market Intelligence

## 🚀 Executive Summary
**Market Scout Agent** is an advanced AI-powered market research tool designed to autonomously conduct deep-dive industry analysis. It replaces manual Googling and data compilation with a multi-agent AI pipeline that gathers real-time data, analyzes competitors, forecasts trends, and generates professional strategic reports in minutes.

Built for business analysts, investors, and founders, it operates in two distinct modes:
1.  **Advaced Mode**: Full deep-dive market research (Market Size, Competitors, Sentiment, Scenarios, Forecasts).
2.  **Simple Mode (Competitor Scout)**: A tactical tracker for finding *new* technical feature launches from specific competitors in the last 7 days.

---

## 🏗️ System Architecture

The application is built on a **Multi-Agent Pipeline** architecture using **Google Gemini 2.5 Flash** as the cognitive engine.

### The 3-Agent Pipeline (Advanced Mode)
1.  **🕵️ Researcher Agent**: 
    *   Aggregates raw data from multiple sources.
    *   Tools: Serper Dev (Google Search), NewsAPI, DuckDuckGo.
    *   Scoring: Evaluates data quality and source credibility.
    *   *Output*: Structured raw data bundle.

2.  **🧠 Analyst Agent**:
    *   Performs cognitive processing using **two focused Gemini calls** (to prevent hallucination).
    *   **Call 1 (Data-Heavy)**: Market size estimation, competitor market share, growth rates.
    *   **Call 2 (Insight-Heavy)**: Sentiment analysis, opportunity detection, SWOT synthesis.
    *   *Output*: JSON-structured analytical insights.

3.  **📝 Reporter Agent**:
    *   Synthesizes the analysis into a C-Suite style Executive Summary.
    *   Ensures all claims are grounded in the researches data.
    *   *Output*: Final report text and metadata.

### Specialized Modules
*   **Simple Mode (Scout)**: A separate lightweight pipeline that strictly hunts for "new features," "launches," and "changelogs" to generate a technical briefing.
*   **Safety Layer**: A global sanitization layer (`_sanitize_nulls`) that ensures 100% type safety by stripping `null` values from AI responses before they reach the UI.
*   **Rate Limiter**: Custom-built thread-safe rate limiter for Gemini API to manage free-tier quotas (15 RPM / 1500 RPD).

---

## 🛠️ Technology Stack

| Component | Technology | Purpose |
| :--- | :--- | :--- |
| **Frontend** | **Streamlit** | Interactive web UI with custom "Premium" CSS styling. |
| **AI Model** | **Gemini 2.5 Flash** | Primary cognitive engine (Speed/Quality balance). |
| **SDK** | **google-genai** | New unified Google AI SDK (migrated from `google-generativeai`). |
| **Search** | **Serper.dev** | High-precision Google Search API. |
| **News** | **NewsAPI v2** | Global news aggregation. |
| **Forecast** | **LightGBM** | Machine Learning model for demand forecasting based on trend data. |
| **Data Processing** | **Pandas / Regex** | Data cleaning and parsing. |
| **Visualization** | **Plotly / Altair** | Interactive charts and gauges. |

---

## ✨ Key Features

### 🧠 Advanced Mode
*   **Market Overview**: Market size (TAM/SAM/SOM), growth rates (CAGR), and key drivers.
*   **Competitor Intelligence**: Detailed table of rivals, market shares (estimated), strengths, and weaknesses.
*   **Scenario Simulator**: "What-if" analysis (e.g., "What if a price war starts?").
*   **Sentiment Gauge**: 0-100 score based on news tone, with positive/negative theme breakdown.
*   **Social Radar**: Twitter/social media sentiment analysis using AI-filtered search results.
*   **Demand Forecast**: LightGBM-powered projection of market interest over the next 12 months.
*   **Opportunity Radar**: Top 3 specific, actionable market opportunities with revenue estimates.
*   **Export**: Download full reports as PDF, CSV, or JSON.

### 🕵️ Simple Mode (Competitor Scout)
*   **Feature Hunting**: Specifically tracks product updates, beta releases, and changelogs.
*   **Noise Filtering**: Ignores marketing fluff to focus on technical/product changes.
*   **PDF Brief**: One-click download of a clean "Competitor Feature Brief."

*(Note: Strategy, Pricing, Market Gaps, and Stock Price features are present in the codebase but currently disabled in the UI per user configuration.)*

---

## 📂 Project Structure

```text
market-scout-agent/
├── app.py                  # Main Streamlit application entry point
├── agents.py               # Core logic for Researcher, Analyst, Reporter agents
├── tools.py                # Legacy tools (Search, News aggregation)
├── tools_new.py            # New tools (Live Stocks, Social Sentiment, LightGBM Forecast)
├── config.py               # Configuration & Environment Variable management
├── simple_mode.py          # Logic for the standalone "Simple Mode" scout
├── scenarios_simulator.py  # Logic for "What-if" scenarios
├── query_history.py        # JSON-based history management
├── .env                    # API Keys (Google, Serper, NewsAPI)
└── components/             # UI Components (Modularized)
    ├── market_overview.py
    ├── competitor_table.py
    ├── sentiment_gauge.py
    ├── social_sentiment.py
    ├── demand_forecast.py
    ├── opportunity_radar.py
    ├── export_report.py
    ├── scenarios_tab.py    # (Conceptually part of the tabs)
    └── ... (Disabled components: pricing, strategy, stocks)
```

---

## ⚙️ Setup & Installation

### Prerequisites
*   Python 3.10+
*   API Keys for: Google Gemini, Serper.dev, NewsAPI.

### Installation
1.  **Clone/Download** the repository.
2.  **Install Dependencies**:
    ```bash
    pip install streamlit google-genai requests pandas plotly lightgbm python-dotenv feedparser newspaper3k
    ```
3.  **Configure Environment**:
    Create a `.env` file in the root directory:
    ```env
    GOOGLE_API_KEY=your_gemini_key_here
    SERP_API_KEY=your_serper_key_here
    NEWSAPI_KEY=your_newsapi_key_here
    ```

### Running the App
```bash
streamlit run app.py
```
Access the app at `http://localhost:8501`.

---

## 🛡️ Robustness & Technical Highlights

This project includes "Industry-Grade" reliability features:

1.  **Global Null Sanitization**: A purely recursive function `_sanitize_nulls` cleans *all* AI responses. It replaces `None` values with type-safe defaults (`0`, `""`, `[]`) before they reach any UI component, eliminating `TypeError` crashes.
2.  **Unified SDK Migration**: Updated to use the modern `google-genai` SDK, replacing the deprecated `google-generativeai` library.
3.  **Self-Healing JSON**: The `get_gemini_json` wrapper automatically detects broken JSON from the AI and triggers a "repair" call to fix syntax errors.
4.  **Rate Limit Management**: A custom `GeminiRateLimiter` class tracks Reqeusts Per Minute (RPM) and Requests Per Day (RPD), implementing wait-times and backing off automatically to stay within free-tier limits.
5.  **State Management**: robust handling of Streamlit session state prevents data leaks between "Advanced" and "Simple" modes.
