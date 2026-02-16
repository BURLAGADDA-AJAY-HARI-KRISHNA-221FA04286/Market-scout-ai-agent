"""
Component 3: Market Overview Panel
Displays high-level market stats, size, growth, TAM/SAM/SOM.
"""
import streamlit as st
import plotly.graph_objects as go


def render_market_overview(market_data: dict, query: str):
    """
    Render the market overview panel with key metrics and TAM/SAM/SOM chart.
    
    Args:
        market_data: Market overview analysis data
        query: Original search query
    """
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, #0f172a, #1e1b4b);
        border-radius: 12px;
        padding: 1.5rem;
        border: 1px solid #334155;
        margin-bottom: 1rem;
    ">
        <h3 style="color: #e2e8f0; margin: 0;">📊 Market Overview: {query.title()}</h3>
        <p style="color: #94a3b8; margin-top: 0.5rem;">{market_data.get('market_summary', 'Analysis in progress...')}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Key Metrics Row
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            label="📊 Market Size",
            value=market_data.get("market_size", "N/A"),
            help="Estimated total market size"
        )
    
    with col2:
        growth = market_data.get("growth_rate", "N/A")
        period = market_data.get("growth_period", "")
        st.metric(
            label="📈 Growth Rate",
            value=growth,
            delta=period,
            help="Year-over-year growth rate"
        )
    
    with col3:
        st.metric(
            label="🎯 TAM",
            value=market_data.get("tam", "N/A"),
            help="Total Addressable Market"
        )
    
    # TAM/SAM/SOM Visualization
    col_chart, col_details = st.columns([3, 2])
    
    with col_chart:
        tam_val = _extract_number(market_data.get("tam", "100"))
        sam_val = _extract_number(market_data.get("sam", "50"))
        som_val = _extract_number(market_data.get("som", "15"))
        
        # Ensure values are proportional
        if tam_val > 0:
            fig = go.Figure(data=[
                go.Funnel(
                    y=["TAM (Total Addressable)", "SAM (Serviceable)", "SOM (Obtainable)"],
                    x=[tam_val, sam_val, som_val],
                    textposition="inside",
                    textinfo="value+percent initial",
                    marker=dict(
                        color=["#6366f1", "#8b5cf6", "#a78bfa"],
                        line=dict(width=2, color="#1e1b4b")
                    ),
                    connector=dict(line=dict(color="#4338ca", width=2))
                )
            ])
            
            fig.update_layout(
                title="TAM / SAM / SOM Breakdown",
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                height=350,
                font=dict(color="#e2e8f0")
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            # Fallback pie chart
            fig = go.Figure(data=[go.Pie(
                labels=["TAM", "SAM", "SOM"],
                values=[60, 30, 10],
                hole=0.4,
                marker=dict(colors=["#6366f1", "#8b5cf6", "#a78bfa"])
            )])
            fig.update_layout(
                title="TAM / SAM / SOM Breakdown",
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                height=350,
                font=dict(color="#e2e8f0")
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col_details:
        st.markdown("##### 🔑 Key Drivers")
        for driver in market_data.get("key_drivers", ["Data not available"]):
            st.markdown(f"✅ {driver}")
        
        st.markdown("##### ⚠️ Key Risks")
        for risk in market_data.get("key_risks", ["Data not available"]):
            st.markdown(f"🔴 {risk}")
        
        # Additional metrics
        st.markdown("---")
        st.markdown(f"**SAM:** {market_data.get('sam', 'N/A')}")
        st.markdown(f"**SOM:** {market_data.get('som', 'N/A')}")


def _extract_number(text: str) -> float:
    """Extract a numeric value from a string like '₹15,200 Cr'."""
    import re
    if not text or text == "N/A":
        return 0
    numbers = re.findall(r'[\d,]+\.?\d*', str(text))
    if numbers:
        try:
            return float(numbers[0].replace(',', ''))
        except ValueError:
            return 0
    return 0
