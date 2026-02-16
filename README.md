# 🚀 Market Scout Agent v2.0

**AI-Powered Market Research Platform** — Transform 20-hour manual research into 3-minute AI-driven insights with live stocks, ML forecasting, and multi-language support.

[![Streamlit](https://img.shields.io/badge/Streamlit-1.38+-FF4B4B?logo=streamlit)](https://streamlit.io)
[![Gemini](https://img.shields.io/badge/Gemini-Flash-4285F4?logo=google)](https://ai.google.dev/)
[![LightGBM](https://img.shields.io/badge/ML-LightGBM-00ADD8?logo=databricks)](https://github.com/microsoft/LightGBM)
[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?logo=python)](https://python.org)

---

## ✨ What is Market Scout Agent?

Market Scout Agent is a production-ready AI research platform that delivers comprehensive market intelligence in minutes. Built with an optimized 3-agent architecture, it combines real-time data, machine learning forecasting, and competitive analysis into actionable insights.

### Key Highlights

| Feature | Description |
|---------|-------------|
| **16 Production Features** | From basic market sizing to ML forecasting |
| **2 API Calls** | Optimized pipeline (was 6-7 Gemini calls) |
| **10+ Charts** | Interactive Plotly visualizations |
| **3 Languages** | English, Hindi, Telugu summaries |
| **30-60 Seconds** | Complete research report generation |
| **PDF Export** | Professional downloadable reports |

---

## 🔥 What's New in v2.0

| Feature | Impact |
|---------|--------|
| 💹 **Live Stock Prices** | Real-time NSE/BSE data via yfinance |
| 🐦 **Social Sentiment** | Twitter/Reddit analysis via Serper |
| 📈 **LightGBM Forecast** | ML-powered 6-month demand predictions |
| 🇮🇳 **GST Calculator** | Interactive pricing calculator for India |
| 🔥 **Pricing Heatmap** | Competitive positioning bubble chart |
| 📚 **Query History** | Save & reload past searches |
| ⚡ **67% API Reduction** | 2 Gemini calls vs 6-7 (3x capacity) |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9 or higher
- API Keys: [Gemini](https://ai.google.dev/), [Serper](https://serper.dev/), [NewsAPI](https://newsapi.org/)

### Installation

```bash
# Clone repository
git clone <your-repo-url>
cd market-scout-agent

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env and add your API keys
```

### Configuration

Create a `.env` file:

```env
GOOGLE_API_KEY=your_gemini_api_key_here
SERP_API_KEY=your_serper_api_key_here
NEWSAPI_KEY=your_newsapi_key_here
ALPHA_VANTAGE_KEY=optional_stock_key_here
```

**Get API Keys:**
- [Gemini API](https://ai.google.dev/) — Free tier: 20 requests/day
- [Serper API](https://serper.dev/) — $50 free credits
- [NewsAPI](https://newsapi.org/) — Free tier: 100 requests/day

### Run the App

```bash
streamlit run app.py
```

Navigate to: **http://localhost:8501**

---

## 📖 Usage Guide

### Basic Workflow

```
1. ENTER QUERY
   ├─ Query: "EV scooters India"
   ├─ Location: India
   └─ Timeframe: 2024-2026

2. CLICK "LAUNCH MARKET SCOUT"
   └─ Watch 3 agents work (30-60s)

3. EXPLORE 10 TABS
   ├─ Market: Size, growth, TAM/SAM/SOM
   ├─ Competitors: Top 5 ranked
   ├─ Pricing: Histogram + GST calculator
   ├─ Heatmap: Price vs share positioning
   ├─ Sentiment: 0-100 score + themes
   ├─ Social: Twitter sentiment
   ├─ Stocks: Live NSE prices
   ├─ Forecast: LightGBM 6-month prediction
   ├─ Opportunities: 3 AI-identified gaps
   └─ Export: Download PDF/CSV/JSON

4. SAVE & RELOAD
   └─ Queries auto-saved in sidebar
```

### Demo Example

**Sample Query**: `EV scooters India`

**Expected Results**:
- Market Size: ₹15,200 Cr
- Growth: +28% YoY
- Top Competitor: Ola Electric (42% share)
- Average Price: ₹1.15L (before GST)
- Sentiment: 78/100 (Positive)
- Opportunity: Tier-2 city expansion

---

## 🏗️ Architecture

```
UI (Streamlit) → 3-Agent Pipeline → Enhancement Layer → Export
                       ↓
            ┌──────────┼──────────┐
            │                     │
      RESEARCHER          DATA SOURCES
    (Serper+NewsAPI)    ├─ yfinance
            │           ├─ LightGBM
            ↓           └─ Serper Social
        ANALYST
   (1 Gemini combined)
            ↓
        REPORTER
    (1 Gemini summary)
            ↓
      FINAL REPORT
```

**API Usage per Query**:
- Serper: 5 calls
- NewsAPI: 1 call
- Gemini: 2 calls (optimized from 6-7!)
- **Total**: 8 API calls

---

## 📊 Features Overview

### Core MVP (8 Features)
✅ Query Input Form  
✅ Progress Tracker  
✅ Market Overview (TAM/SAM/SOM)  
✅ Competitor Analysis (Top 5)  
✅ Pricing Intelligence  
✅ Sentiment Gauge  
✅ Opportunity Radar  
✅ PDF/CSV/JSON Export  

### Production Enhancements (8 Features)
✅ Live Stock Prices (yfinance)  
✅ Social Sentiment (Twitter/Reddit)  
✅ LightGBM Forecasting (ML)  
✅ GST Calculator (India)  
✅ Interactive Charts (Plotly)  
✅ Pricing Heatmap (Bubble)  
✅ Query History (Sidebar)  
✅ Hindi/Telugu Translation  

**See [FEATURES.md](FEATURES.md) for detailed breakdown**

---

## 🎯 Use Cases

| User | Use Case |
|------|----------|
| **Startups** | Validate product ideas in minutes |
| **Investors** | Quick market sizing & due diligence |
| **Product Managers** | Pricing strategy & competitive analysis |
| **Business Analysts** | Automated competitive intelligence |
| **Students** | Fast market landscape understanding |

---

## 🛠️ Tech Stack

### Core
- **Framework**: Streamlit 1.38+
- **Language**: Python 3.9+

### AI & ML
- **LLM**: Google Gemini Flash (latest)
- **ML**: LightGBM 4.5+ + scikit-learn 1.5+

### APIs & Data
- **Search**: Serper API
- **News**: NewsAPI
- **Stocks**: yfinance (free tier)

### Visualization & Export
- **Charts**: Plotly 5.22+
- **PDF**: ReportLab
- **Storage**: JSON (local)

---

## 📁 Project Structure

```
market-scout-agent/
├── app.py                      # Main Streamlit app
├── agents.py                   # 3-agent pipeline (optimized)
├── tools.py                    # API wrappers
├── tools_new.py                # New feature tools
├── config.py                   # Configuration
├── query_history.py            # History manager
├── requirements.txt            # Dependencies
├── .env                        # API keys (create this)
│
├── components/                 # UI components
│   ├── query_input.py
│   ├── progress_tracker.py
│   ├── market_overview.py
│   ├── competitor_table.py
│   ├── pricing_intelligence.py
│   ├── sentiment_gauge.py
│   ├── opportunity_radar.py
│   ├── export_report.py
│   ├── stock_prices.py         # NEW
│   ├── social_sentiment.py     # NEW
│   ├── demand_forecast.py      # NEW
│   └── pricing_heatmap.py      # NEW
│
└── outputs/                    # Generated files
```

---

## ⚡ Performance

| Metric | Value |
|--------|-------|
| Query Processing | 30-60 seconds |
| API Calls | 8 per query |
| Gemini Calls | 2 (was 6-7) |
| Daily Capacity | ~10 queries (free tier) |
| Chart Rendering | <1 second |
| PDF Export | 2-3 seconds |

---

## 🔧 Configuration

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GOOGLE_API_KEY` | ✅ | Gemini API key |
| `SERP_API_KEY` | ✅ | Serper API key |
| `NEWSAPI_KEY` | ✅ | NewsAPI key |
| `ALPHA_VANTAGE_KEY` | ❌ | Optional stock API |

### Config Settings (`config.py`)

```python
GEMINI_MODEL = "gemini-flash-latest"
GEMINI_TEMPERATURE = 0.3
APP_TITLE = "Market Scout Agent"
APP_ICON = "🔍"
```

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [README.md](README.md) | This file - main documentation |
| [FEATURES.md](FEATURES.md) | Detailed feature breakdown |
| [ARCHITECTURE.md](ARCHITECTURE.md) | System design & architecture |
| [COMPLETE_GUIDE.md](COMPLETE_GUIDE.md) | A-to-Z comprehensive guide |

---

## 🤝 Contributing

We welcome contributions! Areas for enhancement:

- [ ] Additional data sources (Crunchbase, patents)
- [ ] Real historical data for LightGBM
- [ ] More language translations
- [ ] Database persistence (PostgreSQL)
- [ ] API rate limiting & caching

### Development Setup

```bash
# Clone repo
git clone <repo-url>
cd market-scout-agent

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run tests (if available)
pytest

# Run app
streamlit run app.py
```

---

## 📝 License

MIT License - See [LICENSE](LICENSE) file for details

---

## 🙏 Acknowledgments

- **Google Gemini** — Powerful LLM for analysis
- **Serper.dev** — Comprehensive search API
- **LightGBM** — Fast gradient boosting
- **Streamlit** — Rapid UI development
- **Plotly** — Interactive charts

---

## 🐛 Troubleshooting

### Common Issues

**1. Quota Exceeded (Gemini API)**
```
Solution: Wait 1 minute or create new API key
Daily limit: 20 requests = ~10 queries with v2.0
```

**2. Import Errors**
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

**3. Streamlit Not Loading**
```bash
# Kill old processes
taskkill /F /IM streamlit.exe  # Windows
pkill -9 streamlit  # Linux/Mac

# Restart
streamlit run app.py
```

**4. API Key Not Loading**
```
Check .env file format:
GOOGLE_API_KEY=AIzaSy...  (no quotes, no spaces)
```

---

## 📞 Support

- **Issues**: Open a GitHub issue
- **Documentation**: See docs/ folder
- **Email**: [your-email]

---

## 🎯 Roadmap

### v2.1 (Next Release)
- [ ] Caching layer for API responses
- [ ] Multi-query comparison
- [ ] Enhanced PDF templates
- [ ] Database persistence

### v3.0 (Future)
- [ ] Real-time data streams
- [ ] Collaborative workspaces
- [ ] Mobile app (React Native)
- [ ] Public API for developers

---

**Version**: 2.0  
**Status**: ✅ Production Ready  
**Last Updated**: 2026-02-11  

**Built with ❤️ using Gemini Flash, Streamlit, and LightGBM**

_Market Scout Agent v2.0 — Transforming market research, one query at a time._ 🚀
