"""
Component 1: Query Input Form
Captures market research request with validation.
"""
import streamlit as st
from config import LOCATIONS, TIMEFRAMES


def render_query_input():
    """
    Render the market research query input form.
    
    Returns:
        tuple: (query, location, timeframe, submitted) or (None, None, None, False)
    """
    st.markdown("""
    <div style="text-align: center; padding: 1rem 0;">
        <h2 style="
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-size: 1.8rem;
            margin-bottom: 0.5rem;
        ">🔍 Enter Your Market Research Query</h2>
        <p style="color: #94a3b8; font-size: 1rem;">
            Describe the market, product, or industry you want to analyze
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    with st.container():
        # Main query input
        query = st.text_input(
            "Market / Product Query",
            placeholder="e.g., EV scooters India 2026, AI tools market, Organic food Guntur",
            help="Enter at least 3 words describing the market you want to research",
            key="market_query"
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            location = st.selectbox(
                "📍 Location / Region",
                options=LOCATIONS,
                index=0,
                help="Select the geographic focus for your research",
                key="location_select"
            )
        
        with col2:
            timeframe = st.selectbox(
                "📅 Timeframe",
                options=TIMEFRAMES,
                index=0,
                help="Select the time period for analysis",
                key="timeframe_select"
            )
        
        # Submit button
        col_left, col_center, col_right = st.columns([1, 2, 1])
        with col_center:
            submitted = st.button(
                "🚀 Launch Market Scout",
                use_container_width=True,
                type="primary",
                key="submit_scout"
            )
        
        # Validation
        if submitted:
            if not query or len(query.strip()) == 0:
                st.error("⚠️ Please enter a market research query.")
                return None, None, None, False
            
            words = query.strip().split()
            if len(words) < 2:
                st.error("⚠️ Please enter at least 2 words for a meaningful search.")
                return None, None, None, False
            
            return query.strip(), location, timeframe, True
        
        return query.strip() if query else "", location, timeframe, False
