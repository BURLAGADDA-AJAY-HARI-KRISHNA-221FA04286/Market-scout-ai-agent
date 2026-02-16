"""
Component 14: Pricing Heatmap Matrix
Displays pricing competitive positioning as a heatmap.
"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import re


def render_pricing_heatmap(pricing_data: dict, competitor_data: dict, query: str):
    """
    Render pricing heatmap showing competitive positioning.
    
    Args:
        pricing_data: Pricing analysis data
        competitor_data: Competitor data for cross-reference
        query: Original search query
    """
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, #0f172a, #1a1a2e);
        border-radius: 12px; padding: 1.5rem;
        border: 1px solid #334155; margin-bottom: 1rem;
    ">
        <h3 style="color: #e2e8f0; margin: 0;">🔥 Pricing Heatmap: {query.title()}</h3>
        <p style="color: #94a3b8; margin-top: 0.5rem;">Competitive pricing landscape analysis</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Extract competitor pricing
    competitors = competitor_data.get("competitors", [])
    
    if not competitors:
        st.info("No competitor pricing data available for heatmap.")
        return
    
    # Build heatmap data
    brands = []
    prices = []
    shares = []
    
    for comp in competitors[:5]:
        brand = comp.get("brand", "Unknown")
        pricing_str = str(comp.get("pricing") or "0")
        share_str = str(comp.get("market_share") or "0")
        
        # Extract numeric price
        price_numbers = re.findall(r'[\d,]+', pricing_str)
        price = float(price_numbers[0].replace(',', '')) if price_numbers else 0
        
        # Extract market share
        share_numbers = re.findall(r'\d+\.?\d*', share_str)
        try:
            share = float(share_numbers[0]) if share_numbers else 0
        except (ValueError, IndexError):
            share = 0
        
        brands.append(brand)
        prices.append(price)
        shares.append(share)
    
    # Create competitive matrix
    st.markdown("##### 🎯 Price vs Market Share Matrix")
    
    if prices and shares:
        fig = go.Figure()
        
        # Bubble chart (price vs share)
        fig.add_trace(go.Scatter(
            x=prices,
            y=shares,
            mode="markers+text",
            text=brands,
            textposition="top center",
            marker=dict(
                size=[s*2 for s in shares],  # Size by market share
                color=prices,
                colorscale="RdYlGn_r",  # Red=expensive, Green=cheap
                showscale=True,
                colorbar=dict(title="Price", tickprefix="₹"),
                line=dict(width=2, color="#1e1b4b")
            ),
            textfont=dict(size=11, color="#e2e8f0")
        ))
        
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=400,
            xaxis=dict(
                title="Price (₹)",
                gridcolor="#334155",
                showgrid=True
            ),
            yaxis=dict(
                title="Market Share (%)",
                gridcolor="#334155",
                showgrid=True
            ),
            font=dict(color="#e2e8f0")
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Pricing segment heatmap
        st.markdown("##### 🌡️ Pricing Segments Heatmap")
        
        segments = pricing_data.get("price_segments", [])
        if segments:
            seg_names = [s.get("segment", f"Seg{i}") for i, s in enumerate(segments)]
            seg_ranges = [s.get("range", "N/A") for s in segments]
            seg_shares = []
            for s in segments:
                share_str = str(s.get("share", "33"))
                numbers = re.findall(r'\d+\.?\d*', share_str)
                try:
                    seg_shares.append(float(numbers[0]) if numbers else 33)
                except (ValueError, IndexError):
                    seg_shares.append(33)
            
            # Create heatmap matrix
            heatmap_data = [[share] for share in seg_shares]
            
            fig2 = go.Figure(data=go.Heatmap(
                z=heatmap_data,
                y=seg_names,
                x=["Market Share"],
                colorscale="Viridis",
                text=[[f"{s}%"] for s in seg_shares],
                texttemplate="%{text}",
                textfont={"size": 16, "color": "white"},
                showscale=True,
                colorbar=dict(title="Share %")
            ))
            
            fig2.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                height=300,
                font=dict(color="#e2e8f0"),
                yaxis=dict(side="left")
            )
            
            st.plotly_chart(fig2, use_container_width=True)
            
            # Segment details
            col1, col2, col3 = st.columns(3)
            colors = ["#22c55e", "#3b82f6", "#f59e0b"]
            
            for idx, seg in enumerate(segments):
                col = [col1, col2, col3][idx % 3]
                with col:
                    st.markdown(f"""
                    <div style="
                        background: linear-gradient(135deg, #1e293b, #334155);
                        border-radius: 10px; padding: 1rem;
                        border-left: 4px solid {colors[idx]};
                    ">
                        <h5 style="color: {colors[idx]}; margin: 0;">
                            {seg.get('segment', 'Segment')}
                        </h5>
                        <p style="color: #94a3b8; font-size: 0.85rem; margin: 0.3rem 0;">
                            Range: {seg.get('range', 'N/A')}
                        </p>
                        <p style="color: #e2e8f0; font-size: 1.2rem; font-weight: bold; margin: 0;">
                            {seg.get('share', 'N/A')} share
                        </p>
                    </div>
                    """, unsafe_allow_html=True)
