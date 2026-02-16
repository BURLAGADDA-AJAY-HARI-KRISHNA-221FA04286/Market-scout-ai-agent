"""
Market Scout Agent v3.1 — INDUSTRY-GRADE Streamlit Application
AI-powered market research with live stocks, LightGBM forecasting,
AI sentiment analysis, GST calculator, and strategic intelligence.
Tech: Streamlit | Gemini 2.5 Flash | Serper API | NewsAPI | yfinance | LightGBM
"""
import streamlit as st
import time
from config import APP_TITLE, APP_ICON, APP_DESCRIPTION, APP_VERSION

# Page configuration
st.set_page_config(
    page_title=f"{APP_TITLE} {APP_VERSION}",
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)
# Premium CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    .stApp {
        background: linear-gradient(135deg, #0a0a1a 0%, #0f172a 50%, #1a1a2e 100%);
        font-family: 'Inter', sans-serif;
    }
    header[data-testid="stHeader"] {
        background: rgba(10, 10, 26, 0.85);
        backdrop-filter: blur(12px);
    }
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, #1e293b, #334155);
        border-radius: 12px;
        padding: 1rem;
        border: 1px solid #475569;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    [data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 20px rgba(99, 102, 241, 0.15);
    }
    [data-testid="stMetricLabel"] { color: #94a3b8 !important; }
    [data-testid="stMetricValue"] { color: #e2e8f0 !important; }
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.75rem 2rem !important;
        font-weight: 600 !important;
        font-size: 1.1rem !important;
        transition: all 0.3s ease !important;
        letter-spacing: 0.02em !important;
    }
    .stButton > button[kind="primary"]:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(99,102,241,0.4) !important;
    }
    .stTextInput > div > div > input {
        background: #1e293b !important;
        border: 1px solid #475569 !important;
        border-radius: 10px !important;
        color: #e2e8f0 !important;
        padding: 0.75rem !important;
    }
    .stTextInput > div > div > input:focus {
        border-color: #6366f1 !important;
        box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.2) !important;
    }
    .stSelectbox > div > div {
        background: #1e293b !important;
        border: 1px solid #475569 !important;
        border-radius: 10px !important;
    }
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #6366f1, #8b5cf6, #a78bfa) !important;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px 8px 0 0;
        padding: 8px 16px;
    }
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    /* Data quality badge */
    .quality-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .quality-high { background: rgba(34, 197, 94, 0.15); color: #22c55e; border: 1px solid rgba(34, 197, 94, 0.3); }
    .quality-medium { background: rgba(251, 191, 36, 0.15); color: #fbbf24; border: 1px solid rgba(251, 191, 36, 0.3); }
    .quality-low { background: rgba(239, 68, 68, 0.15); color: #ef4444; border: 1px solid rgba(239, 68, 68, 0.3); }
</style>
""", unsafe_allow_html=True)


def render_sidebar():
    """Render sidebar with mode selector, API status, and query history."""
    with st.sidebar:
        st.markdown("### ⚙️ Research Mode")
        mode = st.radio(
            "Select Intelligence Level:",
            ("ADVANCED (Market Strategy)", "SIMPLE (Competitor Scout)"),
            index=0 if st.session_state.get("research_mode", "ADVANCED") != "SIMPLE (Competitor Scout)" else 1,
            key="side_mode_select",
        )
        st.session_state.research_mode = mode
        st.markdown("---")

        # --- API Status ---
        st.markdown("### 🤖 API Status")
        try:
            from agents import get_rate_limiter
            from config import GEMINI_MODEL, GEMINI_FALLBACK_MODEL
            rl = get_rate_limiter()
            remaining = rl.calls_remaining
            used = rl.calls_today

            st.markdown(f"**Model:** `{GEMINI_MODEL}`")
            st.markdown(f"**Fallback:** `{GEMINI_FALLBACK_MODEL}`")

            if remaining > 100:
                st.success(f"✅ Budget: {remaining} calls left ({used} used)")
            elif remaining > 30:
                st.warning(f"⚠️ Budget: {remaining} calls left ({used} used)")
            else:
                st.error(f"🔴 Low budget: {remaining} calls left ({used} used)")
        except Exception:
            st.info("API status unavailable")

        st.markdown("---")

        st.markdown("### 📚 Query History")
        try:
            from query_history import get_recent_queries, get_favorites, clear_history

            favorites = get_favorites()
            recent = get_recent_queries(5)

            if favorites:
                st.markdown("#### ⭐ Most Used")
                for fav in favorites[:3]:
                    label = fav['query'][:30] + ("..." if len(fav['query']) > 30 else "")
                    if st.button(f"🔖 {label}", key=f"fav_{fav['query']}", use_container_width=True):
                        st.session_state.load_query = fav
                        st.rerun()

            if recent:
                st.markdown("#### 🕒 Recent")
                for item in recent:
                    label = item['query'][:30] + ("..." if len(item['query']) > 30 else "")
                    if st.button(f"📝 {label}", key=f"rec_{item['query']}", use_container_width=True):
                        st.session_state.load_query = item
                        st.rerun()

            if recent or favorites:
                if st.button("🗑️ Clear History", use_container_width=True):
                    clear_history()
                    st.rerun()
        except Exception:
            st.info("No query history yet")


def detect_user_mode(query: str) -> str:
    """Detect if user is Consumer, Business, or Investor."""
    if not query:
        return "BUSINESS"
    ql = query.lower()
    if any(kw in ql for kw in ["buy", "best", "compare", "under", "budget", "review"]):
        return "CONSUMER"
    elif any(kw in ql for kw in ["stock", "returns", "valuation", "investment", "ipo"]):
        return "INVESTOR"
    return "BUSINESS"


def render_hero():
    """Render the hero/header section."""
    st.markdown(f"""
    <div style="text-align:center; padding:2rem 0 1rem 0;">
        <h1 style="
            font-size: 3rem; font-weight: 700;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.5rem;
        ">{APP_ICON} {APP_TITLE} <span style="font-size:1.5rem;">{APP_VERSION}</span></h1>
        <p style="color:#94a3b8; font-size:1.2rem; max-width:600px; margin:0 auto;">
            {APP_DESCRIPTION} — Industry-Grade Intelligence
        </p>
        <div style="
            display:flex; justify-content:center; gap:1.5rem;
            margin-top:1rem; flex-wrap:wrap; font-size:0.9rem;
        ">
            <span style="color:#3b82f6;">🧠 AI Sentiment</span>
            <span style="color:#f59e0b;">📈 ML Forecast</span>
            <span style="color:#818cf8;">🎲 Scenario Sim</span>
            <span style="color:#ec4899;">🎯 Opportunities</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")


def render_data_quality_badge(quality: dict):
    """Render a data quality indicator badge."""
    score = quality.get("overall", 0)
    if score >= 70:
        cls, label = "quality-high", "HIGH"
    elif score >= 40:
        cls, label = "quality-medium", "MEDIUM"
    else:
        cls, label = "quality-low", "LOW"

    st.markdown(f"""
    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 1rem;">
        <span class="quality-badge {cls}">📊 Data Quality: {label} ({score}/100)</span>
        <span style="color: #64748b; font-size: 0.8rem;">
            Web: {quality.get('source_counts', {}).get('web', 0)} |
            Competitors: {quality.get('source_counts', {}).get('competitor', 0)} |
            News: {quality.get('source_counts', {}).get('news', 0)} |
            Pricing: {quality.get('source_counts', {}).get('pricing', 0)}
        </span>
    </div>
    """, unsafe_allow_html=True)


def main():
    """Main application entry point."""
    from components.query_input import render_query_input
    from components.progress_tracker import ProgressTracker
    from components.market_overview import render_market_overview
    from components.competitor_table import render_competitor_table
    from components.sentiment_gauge import render_sentiment_gauge
    from components.opportunity_radar import render_opportunity_radar
    from components.export_report import render_export_section

    # NEW COMPONENTS
    from components.social_sentiment import render_social_sentiment
    from components.demand_forecast import render_demand_forecast

    from agents import run_full_pipeline, get_gemini_response
    from query_history import save_query

    # Try to import new features
    try:
        from tools_new import (
            analyze_social_sentiment,
            forecast_demand_lightgbm,
        )
        new_features_available = True
    except ImportError:
        new_features_available = False

    # Initialize session state
    for key, default in [
        ("report_data", None), ("is_running", False),
        ("load_query", None), ("simple_result", None),
    ]:
        if key not in st.session_state:
            st.session_state[key] = default

    render_sidebar()
    render_hero()

    # --- INPUT SECTION ---
    mode = st.session_state.get("research_mode", "ADVANCED")

    if "SIMPLE" in str(mode):
        st.markdown("### 🕵️ Competitor Scout (Simple Mode)")
        st.info(
            "Tracks **NEW technical features** released by a competitor in the last 7 days. "
            "Ignores marketing fluff — only real product/tech updates."
        )

        with st.form("simple_scout"):
            query = st.text_input(
                "Enter Company Name",
                placeholder="e.g. Stripe, Uber, OpenAI, Notion, Figma",
            )
            location = "Global"
            timeframe = "Last 7 Days"
            submitted = st.form_submit_button("🔍 Scan Competitor Features", type="primary")

    else:
        query, location, timeframe, submitted = render_query_input()

    # Load from history (only in Advanced mode, since history stores market queries not company names)
    if st.session_state.load_query and "SIMPLE" not in str(mode):
        query = st.session_state.load_query['query']
        location = st.session_state.load_query['location']
        timeframe = st.session_state.load_query['timeframe']
        submitted = True
        st.session_state.load_query = None
    elif st.session_state.load_query:
        # Discard history load in Simple mode — it wouldn't make sense
        st.session_state.load_query = None

    # --- PROCESSING ---
    if submitted and query:
        st.session_state.is_running = True
        st.session_state.report_data = None
        st.session_state.simple_result = None  # Clear cross-mode state

        try:
            save_query(query, location, timeframe)
        except Exception:
            pass

        st.markdown("---")
        tracker = ProgressTracker()
        tracker.setup_ui()

        with st.spinner("🚀 Agent pipeline is working..."):

            # --- SIMPLE MODE ---
            if "SIMPLE" in str(mode):
                from simple_mode import run_competitor_scout

                tracker.add_log(f"🔎 Scouting {query} for new features...")
                tracker.update_progress(15)

                result = run_competitor_scout(query)

                tracker.add_log(f"✅ Searched {result.get('links_found', 0)} links, "
                                f"scraped {result.get('source_count', 0)} sources")
                tracker.update_progress(100)
                tracker.complete()

                st.session_state.simple_result = result
                st.session_state.report_data = None
                st.rerun()
                return

            # --- ADVANCED MODE ---
            report = run_full_pipeline(
                query=query, location=location, timeframe=timeframe,
                log_callback=tracker.add_log,
                progress_callback=tracker.update_progress,
            )

            # === NEW FEATURES ===
            if new_features_available:
                tracker.add_log("💹 Adding production intelligence features...")


                # AI Social Sentiment
                try:
                    tracker.add_log("   🧠 Running AI sentiment analysis...")
                    twitter_sent = analyze_social_sentiment(query, "twitter")
                    report["social_sentiment"] = {"twitter": twitter_sent}
                    tracker.add_log(
                        f"   ✅ Social sentiment: {twitter_sent.get('sentiment_label', '?')} "
                        f"({twitter_sent.get('score', 0)}/100)"
                    )
                except Exception as e:
                    tracker.add_log(f"   ⚠️ Social analysis unavailable: {str(e)[:50]}")
                    report["social_sentiment"] = {}

                # LightGBM Forecast
                try:
                    tracker.add_log("   📈 Running LightGBM demand forecast...")
                    forecast = forecast_demand_lightgbm(query, report)
                    report["demand_forecast"] = forecast
                    tracker.add_log(f"   ✅ Forecast: {forecast.get('predicted_growth', 'N/A')} "
                                    f"(confidence: {forecast.get('confidence', 'N/A')})")
                except Exception as e:
                    tracker.add_log(f"   ⚠️ Forecast unavailable: {str(e)[:50]}")
                    report["demand_forecast"] = {}

                # Hindi Translation
                if location == "India":
                    try:
                        tracker.add_log("   🌐 Generating Hindi summary...")
                        summary = report.get("executive_summary", "")
                        if summary and len(summary) > 50:
                            hindi_prompt = f"Translate to Hindi (keep numbers/brand names in English, no markdown): {summary[:600]}"
                            hindi = get_gemini_response(hindi_prompt, 0.3)
                            report["hindi_summary"] = hindi
                            tracker.add_log("   ✅ Hindi translation ready")
                    except Exception:
                        pass

        tracker.complete()
        st.session_state.report_data = report
        st.session_state.is_running = False
        time.sleep(0.5)
        st.rerun()

    # === RESULTS DISPLAY ===

    # --- SIMPLE MODE RESULTS ---
    if st.session_state.simple_result:
        result = st.session_state.simple_result

        st.markdown("---")
        st.subheader(f"🕵️ Competitor Scout: {result['competitor']}")

        # Metadata bar
        cols = st.columns(4)
        cols[0].metric("📅 Window", result.get("analysis_window", "Last 7 Days")[-20:])
        cols[1].metric("🔗 Links Found", result.get("links_found", 0))
        cols[2].metric("📄 Sources Scraped", result.get("source_count", 0))
        cols[3].metric("📊 Mode", "Simple Scout")

        with st.container():
            st.markdown(result.get("raw_response", "No data found."))

        # PDF Download
        try:
            from components.export_report import generate_simple_pdf
            pdf_bytes = generate_simple_pdf(result['competitor'], result.get("raw_response", ""))
            if pdf_bytes:
                st.download_button(
                    "⬇️ Download Brief (PDF)",
                    data=pdf_bytes,
                    file_name=f"scout_{result['competitor'].replace(' ', '_')}_brief.pdf",
                    mime="application/pdf",
                )
        except Exception as e:
            st.warning(f"PDF generation unavailable: {e}")

        st.markdown("---")
        if st.button("🔄 New Search", key="simple_reset"):
            st.session_state.simple_result = None
            st.rerun()

    # --- ADVANCED MODE RESULTS ---
    elif st.session_state.report_data:
        report = st.session_state.report_data
        q = report.get("metadata", {}).get("query", "Market")

        st.markdown("---")
        st.markdown(f"""
        <div style="text-align:center; padding:1rem 0;">
            <h2 style="color:#e2e8f0;">📋 Research Report: {q.title()}</h2>
            <p style="color:#94a3b8;">
                📍 {report.get('metadata',{}).get('location','N/A')} |
                📅 {report.get('metadata',{}).get('timeframe','N/A')} |
                🤖 {report.get('metadata',{}).get('model','Gemini')}
            </p>
        </div>
        """, unsafe_allow_html=True)

        # Data Quality Badge
        dq = report.get("data_quality", {})
        if dq:
            render_data_quality_badge(dq)

        # Executive Summary
        with st.expander("📝 Executive Summary", expanded=True):
            st.markdown(report.get("executive_summary", "No summary available."))

            if "hindi_summary" in report:
                st.markdown("---")
                st.markdown("#### 🇮🇳 हिंदी में सारांश")
                st.markdown(report["hindi_summary"])


        # Tabbed results
        tab_names = [
            "📊 Market", "🏢 Competitors", "🎲 SCENARIOS",
            "💬 Sentiment", "🧠 Social",
            "📈 Forecast", "🎯 Opportunities",
            "📥 Export",
        ]
        tabs = st.tabs(tab_names)

        with tabs[0]:
            render_market_overview(report.get("market_overview", {}), q)

        with tabs[1]:
            render_competitor_table(report.get("competitors", {}), q)

        # SCENARIOS TAB
        with tabs[2]:
            _render_scenarios_tab(report, q)

        with tabs[3]:
            render_sentiment_gauge(report.get("sentiment", {}), q)

        with tabs[4]:
            render_social_sentiment(report.get("social_sentiment", {}).get("twitter", {}), q)

        with tabs[5]:
            render_demand_forecast(report.get("demand_forecast", {}), q)

        with tabs[6]:
            render_opportunity_radar(report.get("opportunities", {}), q)

        with tabs[7]:
            render_export_section(report, q)

        # New Search
        st.markdown("---")
        _, col_c, _ = st.columns([1, 2, 1])
        with col_c:
            if st.button("🔄 New Research", use_container_width=True):
                st.session_state.report_data = None
                st.rerun()


# ---------------------------------------------------------------------------
# STRATEGY TAB
# ---------------------------------------------------------------------------
def _render_strategy_tab(report, q):
    st.markdown("### 🧠 Business Strategy & Action Plan")

    if "strategy" not in report:
        st.info("Run a new search to generate strategy recommendations.")
        return

    strategy = report["strategy"]

    # Entry Decision
    st.markdown("#### 📍 Entry Decision")
    entry = strategy.get("entry_decision", {})
    action = entry.get("action", "N/A")
    if "ENTER" in action:
        st.success(f"**{action}** — {entry.get('reason', 'N/A')}")
    elif "AVOID" in action:
        st.error(f"**{action}** — {entry.get('reason', 'N/A')}")
    else:
        st.warning(f"**{action}** — {entry.get('reason', 'N/A')}")
    st.write(f"⏱️ **Timeline**: {entry.get('timing', 'N/A')}")

    col_s1, col_s2 = st.columns(2)

    with col_s1:
        st.markdown("#### 💰 Pricing Strategy")
        pricing = strategy.get("pricing_strategy", {})
        st.write(f"**Approach**: {pricing.get('approach', 'N/A')}")
        st.write(f"**Recommended Price**: {pricing.get('recommended_price', 'N/A')}")
        st.write(f"**Positioning**: {pricing.get('positioning', 'N/A')}")
        st.write(f"**Rationale**: {pricing.get('rationale', 'N/A')}")

        st.markdown("#### 🎯 Target Customers")
        segment = strategy.get("target_segment", {})
        st.write(f"**Segment**: {segment.get('segment', 'N/A')}")
        st.write(f"**Profile**: {segment.get('characteristics', 'N/A')}")
        st.write(f"**Market Size**: {segment.get('size', 'N/A')}")

    with col_s2:
        st.markdown("#### ⚡ Differentiation Strategy")
        diff = strategy.get("differentiation", {})
        st.write(f"**Primary Angle**: {diff.get('primary', 'N/A')}")
        st.write(f"**Tagline**: _{diff.get('tagline', 'N/A')}_")
        features = diff.get('key_features', [])
        st.write(f"**Key Features**: {', '.join(features) if features else 'N/A'}")

        st.markdown("#### 🚀 Go-to-Market Plan")
        gtm = strategy.get("gtm_plan", {})
        channels = gtm.get('channels', [])
        st.write(f"**Channels**: {', '.join(channels) if channels else 'N/A'}")
        st.write(f"**Marketing**: {gtm.get('marketing_focus', 'N/A')}")
        st.write(f"**Launch Markets**: {gtm.get('launch_markets', 'N/A')}")

    # 90-Day Execution
    st.markdown("#### 📅 90-Day Execution Roadmap")
    for step in strategy.get("execution_steps", []):
        with st.expander(f"**{step.get('phase', 'Phase')}**"):
            for task in step.get("tasks", []):
                st.write(f"✅ {task}")

    # Revenue Potential
    st.markdown("#### 💰 Revenue Potential")
    revenue = strategy.get("expected_revenue", {})
    col_r1, col_r2, col_r3 = st.columns(3)
    col_r1.metric("Year 1", revenue.get("year_1", "TBD"))
    col_r2.metric("Year 2", revenue.get("year_2", "TBD"))
    col_r3.metric("Year 3", revenue.get("year_3", "TBD"))


# ---------------------------------------------------------------------------
# MARKET GAPS TAB
# ---------------------------------------------------------------------------
def _render_gaps_tab(report, q):
    st.markdown("### 🔍 Market Gap Analysis")

    if "market_gaps" not in report:
        st.info("Run a new search to detect market gaps.")
        return

    gaps = report["market_gaps"]

    # Gap Scores
    gap_score = gaps.get("overall_gap_score", 0)
    demand = gaps.get("demand_score", 0)
    density = gaps.get("competitor_density", 0)

    st.markdown("#### 📊 Gap Score Calculation")
    col_g1, col_g2, col_g3 = st.columns(3)
    col_g1.metric("Demand Score", f"{demand}/100")
    col_g2.metric("Competition Density", f"{density}/100")
    col_g3.metric("GAP SCORE", f"{gap_score}/100")

    interp = gaps.get("interpretation", {})
    if gap_score >= 50:
        st.success(f"**{interp.get('level', '')}**: {interp.get('description', '')}")
    elif gap_score >= 30:
        st.info(f"**{interp.get('level', '')}**: {interp.get('description', '')}")
    else:
        st.warning(f"**{interp.get('level', '')}**: {interp.get('description', '')}")

    st.write(f"**Recommendation**: {interp.get('recommendation', '')}")
    st.markdown("---")

    # Top 3 Opportunities
    st.markdown("#### 🎯 Top 3 Opportunities")
    for opp in gaps.get("top_gaps", []):
        with st.expander(
            f"**#{opp.get('rank', 0)}: {opp.get('title', 'Opportunity')}** "
            f"(Confidence: {opp.get('confidence', 0)}%)",
            expanded=True,
        ):
            st.write(opp.get("description", ""))
            col_o1, col_o2 = st.columns(2)
            with col_o1:
                st.write(f"**Revenue Potential**: {opp.get('revenue_potential', '')}")
            with col_o2:
                st.write(f"**Difficulty**: {opp.get('difficulty', '')}")
            st.write("**Next Steps**:")
            for step in opp.get("next_steps", []):
                st.write(f"  • {step}")

    col_gap1, col_gap2 = st.columns(2)

    with col_gap1:
        if gaps.get("price_band_gaps"):
            st.markdown("#### 💰 Price Band Gaps")
            for gap in gaps["price_band_gaps"]:
                st.write(f"**{gap.get('segment', '')}**: {gap.get('opportunity', '')} — {gap.get('gap_size', '')}")

        if gaps.get("location_gaps"):
            st.markdown("#### 🌍 Geographic Opportunities")
            for loc in gaps["location_gaps"]:
                st.write(f"**{loc.get('location', '')}**: {loc.get('gap_reason', '')}")

    with col_gap2:
        if gaps.get("feature_gaps"):
            st.markdown("#### 🔧 Feature Gaps")
            for feat in gaps["feature_gaps"]:
                st.write(f"**{feat.get('feature', '')}**: {feat.get('opportunity', '')}")

        if gaps.get("weak_competitors"):
            st.markdown("#### ⚠️ Vulnerable Competitors")
            for weak in gaps["weak_competitors"]:
                st.write(f"**{weak.get('competitor', '')}**: {weak.get('attack_strategy', '')}")


# ---------------------------------------------------------------------------
# SCENARIOS TAB
# ---------------------------------------------------------------------------
def _render_scenarios_tab(report, q):
    st.markdown("### 🎲 Strategic Scenarios Simulator")
    st.markdown("What happens if prices change, growth accelerates, or competitors attack?")

    if "scenarios" not in report:
        st.info("Run a new search to generate scenarios.")
        return

    scenarios = report["scenarios"]

    # Price Scenarios
    st.markdown("#### 💰 Price Impact Scenarios")
    for s in scenarios.get("price_scenarios", []):
        with st.expander(f"**{s.get('scenario', '')}**"):
            st.write(f"🛑 **Action**: {s.get('action', '')}")
            st.write(f"📉 **Impact**: {s.get('impact_volume', '')}, {s.get('impact_revenue', '')}")
            st.write(f"⚠️ **Risk**: {s.get('risk', '')}")
            st.info(f"💡 **Advice**: {s.get('recommendation', '')}")

    col_sc1, col_sc2 = st.columns(2)

    with col_sc1:
        st.markdown("#### 📈 Market Growth Models")
        for s in scenarios.get("market_scenarios", []):
            st.write(f"**{s.get('scenario', '')}**")
            st.caption(f"Assumption: {s.get('assumption', '')}")
            st.write(f"➡️ **Strategy**: {s.get('strategy', '')}")
            st.markdown("---")

    with col_sc2:
        st.markdown("#### ⚔️ Competitive War Games")
        for s in scenarios.get("competitor_scenarios", []):
            st.write(f"**{s.get('scenario', '')}**")
            st.caption(f"Trigger: {s.get('trigger', '')}")
            st.write(f"🛡️ **Defense**: {s.get('defensive_move', '')}")
            st.markdown("---")


if __name__ == "__main__":
    main()
