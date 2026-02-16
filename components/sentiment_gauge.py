"""
Component 6: Sentiment Gauge
Customer perception score with gauge chart and theme breakdown.
"""
import streamlit as st
import plotly.graph_objects as go


def render_sentiment_gauge(sentiment_data: dict, query: str):
    """
    Render the sentiment analysis gauge and breakdown.
    
    Args:
        sentiment_data: Sentiment analysis data from agents
        query: Original search query
    """
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, #0f172a, #1a1a2e);
        border-radius: 12px;
        padding: 1.5rem;
        border: 1px solid #334155;
        margin-bottom: 1rem;
    ">
        <h3 style="color: #e2e8f0; margin: 0;">💬 Market Sentiment Analysis: {query.title()}</h3>
        <p style="color: #94a3b8; margin-top: 0.5rem;">Aggregated sentiment from news, social media, and reviews</p>
    </div>
    """, unsafe_allow_html=True)
    
    overall_score = sentiment_data.get("overall_score") or 65
    sentiment_label = sentiment_data.get("sentiment_label") or "Neutral"
    
    # Main gauge and score breakdown
    col_gauge, col_breakdown = st.columns([3, 2])
    
    with col_gauge:
        # Sentiment Gauge Chart
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=overall_score,
            domain={"x": [0, 1], "y": [0, 1]},
            title={"text": f"Overall Sentiment<br><span style='font-size:0.8em;color:#94a3b8'>{sentiment_label}</span>"},
            delta={"reference": 50, "suffix": " vs neutral"},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 2, "tickcolor": "#64748b"},
                "bar": {"color": _get_sentiment_color(overall_score)},
                "bgcolor": "rgba(0,0,0,0)",
                "borderwidth": 2,
                "bordercolor": "#334155",
                "steps": [
                    {"range": [0, 30], "color": "rgba(239, 68, 68, 0.2)"},
                    {"range": [30, 60], "color": "rgba(251, 191, 36, 0.2)"},
                    {"range": [60, 100], "color": "rgba(34, 197, 94, 0.2)"}
                ],
                "threshold": {
                    "line": {"color": "#f8fafc", "width": 3},
                    "thickness": 0.8,
                    "value": overall_score
                }
            }
        ))
        
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            height=300,
            font=dict(color="#e2e8f0", size=14)
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col_breakdown:
        # Score Breakdown
        st.markdown("##### 📊 Sentiment Breakdown")
        
        news_score = sentiment_data.get("news_score") or 70
        social_score = sentiment_data.get("social_score") or 60
        review_score = sentiment_data.get("review_score") or 3.8
        
        # News sentiment
        st.markdown(f"""
        <div style="background: #1e293b; border-radius: 8px; padding: 0.8rem; margin-bottom: 0.5rem; border-left: 4px solid {_get_sentiment_color(news_score)};">
            <span style="color: #94a3b8;">📰 News Sentiment</span><br>
            <span style="font-size: 1.5rem; font-weight: bold; color: {_get_sentiment_color(news_score)};">{news_score}/100</span>
        </div>
        """, unsafe_allow_html=True)
        
        # Social sentiment
        st.markdown(f"""
        <div style="background: #1e293b; border-radius: 8px; padding: 0.8rem; margin-bottom: 0.5rem; border-left: 4px solid {_get_sentiment_color(social_score)};">
            <span style="color: #94a3b8;">💬 Social Sentiment</span><br>
            <span style="font-size: 1.5rem; font-weight: bold; color: {_get_sentiment_color(social_score)};">{social_score}/100</span>
        </div>
        """, unsafe_allow_html=True)
        
        # Review score
        review_color = "#22c55e" if review_score >= 4.0 else "#fbbf24" if review_score >= 3.0 else "#ef4444"
        stars = "⭐" * int(review_score)
        st.markdown(f"""
        <div style="background: #1e293b; border-radius: 8px; padding: 0.8rem; margin-bottom: 0.5rem; border-left: 4px solid {review_color};">
            <span style="color: #94a3b8;">⭐ Average Reviews</span><br>
            <span style="font-size: 1.5rem; font-weight: bold; color: {review_color};">{review_score}/5.0</span>
            <span style="margin-left: 0.5rem;">{stars}</span>
        </div>
        """, unsafe_allow_html=True)
    
    # Theme Analysis
    col_positive, col_negative = st.columns(2)
    
    with col_positive:
        st.markdown("##### 👍 Positive Themes")
        positive_themes = sentiment_data.get("top_positive_themes", [])
        if positive_themes:
            for theme in positive_themes:
                pct = theme.get("percentage", 0)
                name = theme.get("theme", "Unknown")
                desc = theme.get("description", "")
                st.markdown(f"""
                <div style="background: rgba(34, 197, 94, 0.1); border-radius: 8px; padding: 0.6rem; margin-bottom: 0.4rem; border: 1px solid rgba(34, 197, 94, 0.3);">
                    <strong style="color: #22c55e;">{name}</strong> <span style="color: #94a3b8;">({pct}%)</span><br>
                    <span style="color: #cbd5e1; font-size: 0.9rem;">{desc}</span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No positive theme data available.")
    
    with col_negative:
        st.markdown("##### 👎 Negative Themes")
        negative_themes = sentiment_data.get("top_negative_themes", [])
        if negative_themes:
            for theme in negative_themes:
                pct = theme.get("percentage", 0)
                name = theme.get("theme", "Unknown")
                desc = theme.get("description", "")
                st.markdown(f"""
                <div style="background: rgba(239, 68, 68, 0.1); border-radius: 8px; padding: 0.6rem; margin-bottom: 0.4rem; border: 1px solid rgba(239, 68, 68, 0.3);">
                    <strong style="color: #ef4444;">{name}</strong> <span style="color: #94a3b8;">({pct}%)</span><br>
                    <span style="color: #cbd5e1; font-size: 0.9rem;">{desc}</span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No negative theme data available.")
    
    # Sentiment Summary
    summary = sentiment_data.get("sentiment_summary", "")
    if summary:
        st.info(f"📝 **Sentiment Summary:** {summary}")


def _get_sentiment_color(score) -> str:
    """Get color based on sentiment score."""
    if score is None:
        score = 50
    try:
        score = float(score)
    except (ValueError, TypeError):
        score = 50
    if score >= 70:
        return "#22c55e"  # Green
    elif score >= 40:
        return "#fbbf24"  # Yellow
    else:
        return "#ef4444"  # Red
