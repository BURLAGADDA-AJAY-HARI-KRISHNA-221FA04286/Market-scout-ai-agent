"""
Component 10: Social Sentiment Analysis
Displays Twitter/Reddit sentiment analysis.
"""
import streamlit as st
import plotly.graph_objects as go


def render_social_sentiment(social_data: dict, query: str):
    """
    Render social media sentiment analysis.
    
    Args:
        social_data: Social sentiment data from analyze_social_sentiment()
        query: Original search query
    """
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, #0f172a, #1a1a2e);
        border-radius: 12px; padding: 1.5rem;
        border: 1px solid #334155; margin-bottom: 1rem;
    ">
        <h3 style="color: #e2e8f0; margin: 0;">🐦 Social Media Sentiment: {query.title()}</h3>
        <p style="color: #94a3b8; margin-top: 0.5rem;">Aggregated sentiment from Twitter, Reddit, and social platforms</p>
    </div>
    """, unsafe_allow_html=True)
    
    if not social_data or "error" in social_data:
        st.info("No social sentiment data available.")
        return
    
    col_gauge, col_breakdown = st.columns([2, 1])
    
    with col_gauge:
        # Sentiment donut chart
        positive_pct = social_data.get("positive_percentage", 50)
        negative_pct = social_data.get("negative_percentage", 50)
        
        fig = go.Figure(data=[go.Pie(
            labels=["Positive", "Negative"],
            values=[positive_pct, negative_pct],
            hole=0.6,
            marker=dict(colors=["#22c55e", "#ef4444"]),
            textinfo="percent+label",
            textposition="outside",
            textfont=dict(size=14, color="#e2e8f0")
        )])
        
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            height=300,
            showlegend=False,
            font=dict(color="#e2e8f0"),
            annotations=[dict(
                text=f"<b>{social_data.get('sentiment_label', 'Neutral')}</b><br>{social_data.get('score', 50)}/100",
                x=0.5, y=0.5,
                font_size=18,
                showarrow=False,
                font_color="#e2e8f0"
            )]
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col_breakdown:
        st.markdown("##### 📊 Platform Details")
        
        platform = social_data.get("platform", "Twitter").title()
        mentions = social_data.get("total_mentions", 0)
        score = social_data.get("score", 50)
        
        st.markdown(f"""
        <div style="background: #1e293b; border-radius: 10px; padding: 1rem; margin-bottom: 0.5rem;">
            <span style="color: #94a3b8; font-size: 0.9rem;">Platform</span><br>
            <span style="color: #e2e8f0; font-size: 1.3rem; font-weight: bold;">🐦 {platform}</span>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div style="background: #1e293b; border-radius: 10px; padding: 1rem; margin-bottom: 0.5rem;">
            <span style="color: #94a3b8; font-size: 0.9rem;">Total Mentions</span><br>
            <span style="color: #e2e8f0; font-size: 1.3rem; font-weight: bold;">{mentions}</span>
        </div>
        """, unsafe_allow_html=True)
        
        sentiment_color = "#22c55e" if score >= 60 else "#ef4444" if score < 40 else "#fbbf24"
        st.markdown(f"""
        <div style="background: #1e293b; border-radius: 10px; padding: 1rem;">
            <span style="color: #94a3b8; font-size: 0.9rem;">Sentiment Score</span><br>
            <span style="color: {sentiment_color}; font-size: 1.3rem; font-weight: bold;">{score}/100</span>
        </div>
        """, unsafe_allow_html=True)
    
    # Sample mentions
    st.markdown("##### 💬 Sample Mentions")
    mentions_list = social_data.get("sample_mentions", [])
    
    if mentions_list:
        for idx, mention in enumerate(mentions_list[:3]):
            if mention.strip():
                st.markdown(f"""
                <div style="
                    background: rgba(100, 116, 139, 0.1);
                    border-left: 3px solid #6366f1;
                    border-radius: 8px; padding: 0.8rem;
                    margin-bottom: 0.5rem;
                ">
                    <span style="color: #cbd5e1; font-size: 0.9rem;">{mention[:200]}...</span>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("No sample mentions available.")
