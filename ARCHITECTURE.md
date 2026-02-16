# 🏗️ Market Scout Agent v2.0 - Architecture

## System Overview

Market Scout Agent is an AI-powered market research platform built with a **3-agent pipeline architecture** optimized for minimal API usage while delivering comprehensive insights.

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     USER INTERFACE (Streamlit)                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Query Input  │  │  10 Tabs     │  │ Query History│          │
│  │  Component   │  │  Results     │  │   Sidebar    │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                  3-AGENT PIPELINE (Optimized)                    │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  1️⃣ RESEARCHER AGENT                                     │   │
│  │     • aggregate_search_data()                            │   │
│  │     • Serper API: 4 concurrent searches                  │   │
│  │     • NewsAPI: 1 news fetch                              │   │
│  │     • Formats data for analysis                          │   │
│  │     API Calls: 5 (4 Serper + 1 NewsAPI)                 │   │
│  └─────────────────────────────────────────────────────────┘   │
│                          │                                        │
│                          ▼                                        │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  2️⃣ ANALYST AGENT (OPTIMIZED)                            │   │
│  │     • Single combined Gemini prompt                      │   │
│  │     • Analyzes: Market + Competitors + Pricing +         │   │
│  │                 Sentiment + Opportunities                │   │
│  │     • Returns structured JSON                            │   │
│  │     API Calls: 1 Gemini (was 5!)                        │   │
│  └─────────────────────────────────────────────────────────┘   │
│                          │                                        │
│                          ▼                                        │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  3️⃣ REPORTER AGENT                                       │   │
│  │     • Generates executive summary                        │   │
│  │     • Final report compilation                           │   │
│  │     API Calls: 1 Gemini                                  │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                    ENHANCEMENT LAYER (New Features)              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Live Stocks  │  │   Social     │  │  LightGBM    │          │
│  │  (yfinance)  │  │  Sentiment   │  │  Forecast    │          │
│  │  0 API calls │  │  1 Serper    │  │  Local ML    │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                    STORAGE & EXPORT                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Query History│  │  PDF Export  │  │  CSV/JSON    │          │
│  │  (JSON)      │  │  (ReportLab) │  │   Export     │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
```

---

## Tech Stack

### Core Framework
- **Streamlit 1.38+**: Web UI framework
- **Python 3.9+**: Base language

### AI & ML
- **Google Gemini Flash (latest)**: LLM for analysis (2 calls/query)
- **LightGBM 4.5+**: Gradient boosting for demand forecasting
- **scikit-learn 1.5+**: ML utilities

### APIs & Data
- **Serper API**: Web search, competitors, pricing, news (5 calls/query)
- **NewsAPI**: Supplementary news articles (1 call/query)
- **yfinance**: Live stock prices (free, no quota)

### Visualization
- **Plotly 5.22+**: 11+ interactive charts

### Export & Storage
- **ReportLab**: PDF generation
- **JSON**: Query history persistence

---

## API Usage Breakdown (OPTIMIZED)

### Per Query:
```
TOTAL API CALLS: 8 calls per query (was 12-13)

Breakdown:
├── Serper API:   5 calls
│   ├── Market search:      1
│   ├── Competitor search:  1
│   ├── Pricing search:     1
│   ├── News search:        1
│   └── Social sentiment:   1
│
├── NewsAPI:      1 call
│   └── Articles fetch:     1
│
└── Gemini:       2 calls (OPTIMIZED from 6-7!)
    ├── Combined analysis:  1 (replaces 5 separate calls)
    └── Executive summary:  1
```

### Optimization Achievement:
- **67% reduction** in Gemini calls (6-7 → 2)
- **Daily capacity**: 10 queries (was 3)
- **Same quality**: All analyses preserved

---

## Data Flow

```
1. USER INPUT
   └─> query, location, timeframe

2. RESEARCHER (30% progress)
   ├─> Serper: market data
   ├─> Serper: competitors
   ├─> Serper: pricing
   ├─> Serper: news
   ├─> NewsAPI: articles
   └─> Formatted text output

3. ANALYST (70% progress)
   ├─> Gemini combined prompt (ALL 5 analyses)
   └─> Structured JSON:
       ├─> market_overview
       ├─> competitors
       ├─> pricing
       ├─> sentiment
       └─> opportunities

4. REPORTER (90% progress)
   ├─> Gemini summary prompt
   └─> Executive summary text

5. ENHANCEMENT (95% progress)
   ├─> yfinance: live stocks
   ├─> Serper: social sentiment
   └─> LightGBM: forecast

6. OUTPUT (100%)
   └─> Complete report JSON + UI rendering
```

---

## Component Architecture

### UI Components (`components/`)

```
components/
├── query_input.py           # User input form
├── progress_tracker.py      # Real-time agent logs
├── market_overview.py       # TAM/SAM/SOM funnel
├── competitor_table.py      # Top 5 competitors + charts
├── pricing_intelligence.py  # Price analysis + GST calculator
├── sentiment_gauge.py       # Sentiment score + themes
├── opportunity_radar.py     # 3 market opportunities
├── export_report.py         # PDF/CSV/JSON export
├── stock_prices.py          # NEW: Live stock cards
├── social_sentiment.py      # NEW: Twitter sentiment
├── demand_forecast.py       # NEW: LightGBM forecast
└── pricing_heatmap.py       # NEW: Price/share heatmap
```

### Backend Modules

```
agents.py          # 3-agent pipeline (OPTIMIZED)
tools.py           # API wrappers (Serper, NewsAPI)
tools_new.py       # New feature tools (stocks, sentiment, forecast)
config.py          # Environment config & constants
query_history.py   # Local JSON query persistence
app.py             # Main Streamlit application
```

---

## Key Design Decisions

### 1. **Agent Pipeline Pattern**
- Separation of concerns: Research → Analysis → Reporting
- Each agent has single responsibility
- Easy to test and debug individual stages

### 2. **API Optimization**
- Combined Gemini prompts to reduce calls by 67%
- Single comprehensive JSON response
- Fallback data structures for resilience

### 3. **Component-Based UI**
- Modular, reusable components
- Each feature in separate file
- Easy to add/remove features

### 4. **Progressive Enhancement**
- Base analysis always succeeds
- New features added in enhancement layer
- Graceful degradation if APIs fail

### 5. **Local-First Storage**
- Query history stored as JSON (no database needed)
- LightGBM model runs locally (no API)
- yfinance free tier (no quota limits)

---

## Performance Characteristics

| Metric | Value |
|--------|-------|
| **Query Processing Time** | 30-60 seconds |
| **API Latency** | 15-20 seconds total |
| **Gemini Calls** | 2 per query |
| **Serper Calls** | 5 per query |
| **Daily Capacity (free tier)** | ~10 queries |
| **Chart Rendering Time** | <1 second |
| **PDF Export Time** | 2-3 seconds |

---

## Security & Configuration

### Environment Variables (`.env`)
```bash
GOOGLE_API_KEY=your_gemini_key
SERP_API_KEY=your_serper_key
NEWSAPI_KEY=your_newsapi_key
ALPHA_VANTAGE_KEY=optional_stock_key
```

### API Key Management
- Loaded via `python-dotenv`
- Never committed to version control (`.gitignore`)
- Centralized in `config.py`

---

## Scalability Considerations

### Current Limitations (Free Tier)
- **Gemini**: 20 requests/day = ~10 queries
- **Serper**: 2,500 total credits = ~500 queries
- **NewsAPI**: 100 requests/day = ~100 queries

### Scaling Options
1. **Upgrade to Paid Tiers**
   - Gemini: 1500 requests/day
   - Unlimited Serper credits
   
2. **Caching Layer**
   - Cache Gemini responses for 24 hours
   - Reduce duplicate queries
   
3. **Database Migration**
   - PostgreSQL for query history
   - Redis for real-time caching
   
4. **Async Processing**
   - Queue system for batch queries
   - Background workers

---

## Deployment Architecture

### Local Development
```
Streamlit → localhost:8501
├── Hot reload enabled
├── .env file configuration
└── Local file system storage
```

### Production Deployment
```
Streamlit Cloud / AWS / Azure
├── Environment variables via platform
├── S3/Blob storage for exports
├── CDN for static assets
└── Load balancer for multiple instances
```

---

## Error Handling

### Graceful Degradation
1. **API Failures**: Fallback to default data structures
2. **Quota Exceeded**: Clear error messages with solutions
3. **Parse Errors**: Fallback data prevents crashes
4. **Missing Data**: "N/A" placeholders maintain UI structure

### Logging Strategy
- Real-time progress logs visible to user
- Backend error tracking for debugging
- API response validation before parsing

---

## Future Architecture Enhancements

1. **Microservices Split**
   - Separate research, analysis, reporting services
   - Independent scaling
   
2. **Event-Driven Architecture**
   - Message queue for agent communication
   - Async processing pipeline
   
3. **Multi-Model Support**
   - Plug different LLMs (Claude, GPT-4, etc.)
   - A/B testing framework
   
4. **Real-Time Data Streams**
   - WebSocket for live updates
   - Streaming Gemini responses

---

**Version**: 2.0  
**Last Updated**: 2026-02-11  
**Architecture Status**: Production-Ready ✅
