# 🦅 Market Scout Agent v3.1 — The Definitive Documentation

**Industry-Grade AI Market Intelligence System**
*Autonomous Research | Strategic Analysis | Competitive Intelligence*

---

## 📑 Table of Contents
1.  [Project Overview](#project-overview)
2.  [Target Audience & Use Cases](#target-audience-use-cases)
3.  [System Architecture](#system-architecture)
4.  [Agentic Features & AI Capabilities](#agentic-features-ai-capabilities)
5.  [Project Structure & File Organization](#project-structure-file-organization)
6.  [Core Functionalities & Modules](#core-functionalities-modules)
7.  [Technical Implementation Details](#technical-implementation-details)
8.  [Data Pipeline & Workflow](#data-pipeline-workflow)
9.  [Setup & Installation Guide](#setup-installation-guide)

---

## 1. Project Overview
**Market Scout Agent** is an advanced, autonomous AI application designed to revolutionize market research. It replaces hours of manual Googling, reading reports, and compiling spreadsheets with a streamlined, multi-agent AI pipeline.

Using **Google Gemini 2.5 Flash** as its cognitive engine, it can:
*   Conduct deep-dive industry analysis in minutes.
*   Identify emerging market trends and opportunities.
*   Track competitor moves and new product launches.
*   Generate C-Suite level executive summaries and strategic recommendations.

The system operates in two distinct modes:
*   **🧠 Advanced Mode**: Full-spectrum market analysis (Market Size, Competitors, Sentiment, Scenarios, Forecasts).
*   **🕵️ Simple Mode (Competitor Scout)**: A tactical tracker focusing strictly on *new* technical feature launches from specific competitors in the last 7 days.

---

## 2. Target Audience & Use Cases

### 🎯 Who is this for?
*   **Founders & Entrepreneurs**: Validate business ideas, detailed competitor analysis, and find market gaps.
*   **Product Managers**: Track competitor feature releases and discover user pain points.
*   **Investors & VCs**: Due diligence on market size (TAM/SAM/SOM) and growth potential.
*   **Business Analysts**: Automate the collection of raw market data and initial synthesis.
*   **Marketing Teams**: Understand brand sentiment and social perception.

### 💡 Key Use Cases
1.  **"Should I build this?"**: Enter a startup idea → Get market size, competitor density, and risk analysis.
2.  **"What is Competitor X doing?"**: Use Simple Scout mode → Get a list of their technical updates from the last week.
3.  **"Identify Market Gaps"**: The Opportunity Radar finds underserved niches ripe for disruption.
4.  **"Scenario Planning"**: What happens if a price war starts? The Scenario Simulator models potential outcomes.

---

## 3. System Architecture

The application is built on a robust **Multi-Agent Pipeline** architecture. This ensures modularity, scalability, and high-quality outputs by separating concerns.

### 🏗️ The 3-Agent Pipeline (Advanced Mode)

1.  **🕵️ Researcher Agent (`researcher_agent`)**
    *   **Role**: The Data Collector.
    *   **Task**: Aggregates raw data from the internet. It does *not* analyze; it only gathers.
    *   **Tools**: Serper Dev (Google Search), NewsAPI, DuckDuckGo.
    *   **Quality Control**: Scores data credibility and source diversity.
    *   **Output**: A structured raw data bundle (JSON).

2.  **🧠 Analyst Agent (`analyst_agent`)**
    *   **Role**: The Cognitive Processor.
    *   **Task**: Processes the raw data to extract insights. Uses **two focused Gemini calls** to prevent hallucination:
        *   **Call 1 (Data-Heavy)**: Market size estimation, competitor market share, growth rates.
        *   **Call 2 (Insight-Heavy)**: Sentiment analysis, opportunity detection, SWOT synthesis.
    *   **Output**: Deeply structured JSON analysis (Market, Competitors, Sentiment, Opportunities).

3.  **📝 Reporter Agent (`reporter_agent`)**
    *   **Role**: The Synthesizer.
    *   **Task**: Turns the JSON analysis into a human-readable, professional report.
    *   **Constraint**: STRICTLY grounded in the provided data. No outside knowledge injection allowed.
    *   **Output**: A C-Suite style Executive Summary and detailed text sections.

---

## 4. Technology Stack & Dependencies

This system is built using a modern Python stack optimized for AI agent development:

### Core Frameworks
*   **Python 3.10+**: Robust backend logic and type safety.
*   **Streamlit**: Rapid frontend development for data apps.
*   **Google GenAI SDK (`google-genai`)**: The new unified cognitive interface to Gemini models.

### Data & Search
*   **Serper.dev**: High-precision Google Search API for retrieving live market data.
*   **NewsAPI v2**: Aggregates breaking news from 80,000+ sources worldwide.
*   **DuckDuckGo Search (`duckduckgo-search`)**: Backup search engine for broader coverage.
*   **Pandas**: Data manipulation and structured DataFrame operations.

### Machine Learning & NLU
*   **Google Gemini 2.5 Flash**: The primary Large Language Model (LLM) for reasoning, extraction, and synthesis.
*   **LightGBM**: Gradient boosting framework for demand forecasting (trend prediction).
*   **NLTK / TextBlob** (Implicit): Used for basic text processing and sentiment tokenization.

### Utilities & Infrastructure
*   **Pydantic** (Implicit via SDKs): Data validation and typing.
*   **Python-dotenv**: Environment variable management for API keys.
*   **Requests**: Robust HTTP client for external API calls.
*   **Feedparser**: RSS feed consumption for real-time updates.
*   **Newspaper3k**: Article scraping and full-text extraction.

### Visualization
*   **Plotly Express**: Interactive charts (Market trends, Pie charts).
*   **Altair / Vega-Lite**: Declarative statistical visualizations.

---

## 5. Agentic Features & AI Capabilities

This project leverages cutting-edge **Agentic AI** patterns:

*   **Decomposition**: Breaking a complex "Market Research" task into smaller sub-tasks (Research → Analyze → Report).
*   **Tool Use**: The agents autonomously use external tools (Search APIs, News APIs) to gather "ground truth" data.
*   **Self-Healing JSON**: The `get_gemini_json` wrapper automatically detects broken JSON from the AI and triggers a "repair" call to fix syntax errors without user intervention.
*   **Reflection (Implicit)**: The Analyst Agent reviews the Researcher's data before generating insights.
*   **Structured Output**: Forces the LLM to output strict JSON schemas, enabling reliable downstream processing (charts, graphs).
*   **Global Sanitization**: A recursive `_sanitize_nulls` function ensures 100% type safety by stripping `null` values from AI responses before they reach the UI.
*   **Rate Limiting**: Custom-built thread-safe rate limiter for Gemini API to manage free-tier quotas (15 RPM / 1500 RPD).

---

## 5. Project Structure & File Organization

```bash
market-scout-agent/
├── app.py                  # 🚀 Main Streamlit Application (Entry Point)
├── agents.py               # 🧠 Core Agent Logic (Researcher, Analyst, Reporter + Pipeline)
├── tools.py                # 🛠️ Legacy Tools (Serper Search, News Aggregation)
├── tools_new.py            # 🛠️ New Tools (Social Sentiment, LightGBM Forecast)
├── config.py               # ⚙️ Configuration & Environment Variables
├── simple_mode.py          # 🕵️ Simple Mode Logic (Standalone Competitor Scout)
├── scenario_simulator.py   # 🎲 Scenario Simulation Logic
├── market_gap_detector.py  # 📊 Market Gap Detection Logic (Module present, UI disabled)
├── strategy_generator.py   # ♟️ Strategy Generation Logic (Module present, UI disabled)
├── query_history.py        # 📚 History Management (JSON persistence)
├── .env                    # 🔑 API Keys (Google, Serper, NewsAPI)
└── components/             # 🧩 UI Modules (Streamlit Components)
    ├── market_overview.py
    ├── competitor_table.py
    ├── sentiment_gauge.py
    ├── social_sentiment.py
    ├── demand_forecast.py
    ├── opportunity_radar.py
    ├── export_report.py
    ├── pricing_intelligence.py (Disabled in UI)
    ├── pricing_heatmap.py (Disabled in UI)
    └── stock_prices.py (Disabled in UI)
```

---

## 6. Core Functionalities & Modules

### 📊 Market Overview
*   **TAM/SAM/SOM Calculation**: Estimates Total Addressable Market, Serviceable Available Market, and Serviceable Obtainable Market.
*   **Growth Metrics**: Calculates CAGR (Compound Annual Growth Rate) based on historical data points found in search.
*   **Key Drivers**: Identifies what is pushing the market forward (e.g., "AI adoption", "Remote work").

### 🏢 Competitor Intelligence
*   **Rival Table**: Lists top 5 competitors with their estimated market share, strengths, and weaknesses.
*   **Feature Comparison**: What do they have that you don't?
*   **Pricing Analysis**: (Module available) Estimates pricing tiers (Budget, Mid-range, Premium).

### 🎲 Scenario Simulator
*   **"What-If" Analysis**: Models potential future states.
*   *Example*: "What if a major competitor lowers prices by 20%?" → Agent predicts impact on margins and market share.
*   *Example*: "What if new regulation passes?" → Agent predicts compliance costs and barriers to entry.

### 📈 Demand Forecast (LightGBM)
*   **Time-Series Proxy**: Uses search volume trends and news frequency as a proxy for demand.
*   **ML Model**: A LightGBM regressor trains on this proxy data to predict "Interest Level" for the next 12 months.
*   **Confidence Score**: AI evaluates the reliability of the forecast based on data density.

### 🧠 Sentinel (Sentiment & Social)
*   **News Sentiment**: Analyzes the tone of top 20 news articles (Positive/Negative/Neutral).
*   **Social Radar**: Scrapes Twitter/Reddit discussions (via search results) to find "raw" user opinions.
*   **Theme Extraction**: Identifies recurring topics (e.g., "High price", "Great support").

### 🕵️ Competitor Scout (Simple Mode)
*   **Focused Crawling**: Targets specific queries like "Competitor X changelog", "Competitor X new features".
*   **Date Filtering**: Strictly enforces a "Last 7 Days" filter on search results.
*   **Noise Reduction**: Uses negative keywords to filter out marketing fluff, job postings, and stock news.

---

## 7. Technical Implementation Details

### ⚡ The "Sanitize Nulls" Safety Layer
Gemini often returns `null` for fields it can't find (e.g., `{"market_share": null}`). In Python, `dict.get("market_share", 0)` returns `None` (not 0) because the key exists!
**Solution**: We implemented `_sanitize_nulls(obj)` in `agents.py`. This recursive function traverses the entire JSON output from Gemini and replaces:
*   `None` → `""` (for strings)
*   `None` → `0` (for numbers, if key contains "score", "share", etc.)
*   `None` → `[]` (for lists)
This eliminates 99% of `TypeError` crashes in the UI.

### 🔄 Rate Limiting Architecture
The `GeminiRateLimiter` class in `agents.py` is a thread-safe singleton that enforces:
*   **RPM (Requests Per Minute)**: Max 15 calls.
*   **RPD (Requests Per Day)**: Max 1,500 calls (Free Tier).
*   **Cool-down**: Automatically sleeps if limits are hit.
*   **Fallback**: Can be configured to switch models if one is exhausted.

### 📄 Document Processing
*   **Newspaper3k**: used to extract full text from news URLs.
*   **Feedparser**: parses RSS feeds for the latest updates.

---

## 8. Data Pipeline & Workflow

1.  **User Input**: Query enters via `app.py`.
2.  **Dispatcher**:
    *   If **Simple Mode**: Route to `simple_mode.py`.
    *   If **Advanced Mode**: Route to `agents.run_full_pipeline()`.
3.  **Research Phase**: `researcher_agent` calls Serper API (4x queries) + NewsAPI.
4.  **Analysis Phase**: `analyst_agent` calls Gemini (2x) with the raw data.
    *   *Self-Correction*: If Gemini output is invalid JSON, the system auto-retries with a "Fix this JSON" prompt.
5.  **Refinement Phase**: Data passes through `_sanitize_nulls`.
6.  **Reporting Phase**: `reporter_agent` generates the summary.
7.  **Visualization Phase**: `app.py` renders the sanitized data into Streamlit components.

---

## 9. Setup & Installation Guide

### Prerequisites
*   **Python 3.10+** (Required)
*   **API Keys**:
    *   Google AI Studio (Gemini)
    *   Serper.dev (Google Search)
    *   NewsAPI (Global News)

### Installation Steps
1.  **Clone the Repository**:
    ```bash
    git clone https://github.com/your-repo/market-scout-agent.git
    cd market-scout-agent
    ```

2.  **Install Python Dependencies**:
    ```bash
    pip install -r requirements.txt
    # OR manually:
    pip install streamlit google-genai requests pandas plotly lightgbm python-dotenv feedparser newspaper3k
    ```

3.  **Configure Environment**:
    Create a `.env` file in the root directory:
    ```env
    GOOGLE_API_KEY=your_gemini_key_here
    SERP_API_KEY=your_serper_key_here
    NEWSAPI_KEY=your_newsapi_key_here
    ```

4.  **Run the Application**:
    ```bash
    streamlit run app.py
    ```
    The app will open in your browser at `http://localhost:8501`.

---
**Market Scout Agent** — *Empowering Strategic Decisions with AI.*
