"""
Component 5: Pricing Intelligence
Price range histogram, segments, and recommended pricing.
"""
import streamlit as st
import plotly.graph_objects as go
import re


def render_pricing_intelligence(pricing_data: dict, query: str):
    """
    Render the pricing intelligence panel with histogram and segments.
    
    Args:
        pricing_data: Pricing analysis data from agents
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
        <h3 style="color: #e2e8f0; margin: 0;">💰 Pricing Intelligence: {query.title()}</h3>
        <p style="color: #94a3b8; margin-top: 0.5rem;">Pricing analysis and competitive positioning</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Key Pricing Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="💰 Price Range (Low)",
            value=pricing_data.get("price_range_low", "N/A"),
        )
    
    with col2:
        st.metric(
            label="💰 Price Range (High)",
            value=pricing_data.get("price_range_high", "N/A"),
        )
    
    with col3:
        st.metric(
            label="📊 Average Price",
            value=pricing_data.get("average_price", "N/A"),
        )
    
    with col4:
        recommended = pricing_data.get("recommended_entry_price", "N/A")
        discount = pricing_data.get("discount_percentage", "")
        st.metric(
            label="🎯 Recommended Entry",
            value=recommended,
            delta=f"-{discount} below avg" if discount and discount != "N/A" else None,
            delta_color="normal"
        )
    
    # Charts
    col_hist, col_segments = st.columns(2)
    
    with col_hist:
        st.markdown("##### 📊 Price Distribution")
        
        segments = pricing_data.get("price_segments", [])
        if segments:
            seg_names = [s.get("segment", f"Segment {i+1}") for i, s in enumerate(segments)]
            seg_shares = []
            for s in segments:
                share_str = str(s.get("share", "33"))
                numbers = re.findall(r'\d+\.?\d*', share_str)
                try:
                    seg_shares.append(float(numbers[0]) if numbers else 33)
                except (ValueError, IndexError):
                    seg_shares.append(33)
            
            colors = ["#22c55e", "#3b82f6", "#f59e0b"]
            
            fig = go.Figure(data=[
                go.Bar(
                    x=seg_names,
                    y=seg_shares,
                    marker=dict(
                        color=colors[:len(seg_names)],
                        line=dict(color="#1e1b4b", width=2)
                    ),
                    text=[f"{v:.0f}%" for v in seg_shares],
                    textposition="auto",
                    textfont=dict(color="white", size=14)
                )
            ])
            
            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                height=350,
                xaxis=dict(
                    title="Price Segment",
                    gridcolor="#334155"
                ),
                yaxis=dict(
                    title="Market Share (%)",
                    gridcolor="#334155"
                ),
                font=dict(color="#e2e8f0")
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Price segment data not available.")
    
    with col_segments:
        st.markdown("##### 🎯 Competitive Pricing Matrix")
        
        segments = pricing_data.get("price_segments", [])
        if segments:
            # Create a gauge-like visualization for each segment
            fig = go.Figure()
            
            for i, seg in enumerate(segments):
                name = seg.get("segment", f"Tier {i+1}")
                price_range = seg.get("range", "N/A")
                share_str = str(seg.get("share", "33"))
                numbers = re.findall(r'\d+\.?\d*', share_str)
                try:
                    share = float(numbers[0]) if numbers else 33
                except (ValueError, IndexError):
                    share = 33
                
                fig.add_trace(go.Bar(
                    x=[share],
                    y=[f"{name}\n{price_range}"],
                    orientation='h',
                    marker=dict(
                        color=["#22c55e", "#3b82f6", "#f59e0b"][i % 3],
                        line=dict(color="#1e1b4b", width=1)
                    ),
                    text=f"{share:.0f}%",
                    textposition="auto",
                    name=name,
                    showlegend=False
                ))
            
            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                height=350,
                xaxis=dict(title="Market Share (%)", gridcolor="#334155"),
                yaxis=dict(gridcolor="#334155"),
                font=dict(color="#e2e8f0"),
                barmode='stack' if len(segments) <= 1 else 'group'
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Pricing matrix data not available.")
    
    # Pricing Insight
    insight = pricing_data.get("pricing_insight", "")
    if insight:
        st.info(f"💡 **Pricing Strategy Recommendation:** {insight}")
    
    # GST Calculator for India Market
    st.markdown("---")
    st.markdown("##### 🇮🇳 GST Pricing Calculator (India)")
    
    col_gst1, col_gst2 = st.columns([2, 3])
    
    with col_gst1:
        # Extract average price for calculation
        avg_price_str = str(pricing_data.get("average_price") or "₹0")
        price_numbers = re.findall(r'[\d,]+', avg_price_str)
        default_price = float(price_numbers[0].replace(',', '')) if price_numbers else 115000.0
        
        # Ensure default price is valid
        if default_price < 0: default_price = 0.0
        
        base_price = st.number_input(
            " Base Price (₹)",
            min_value=0.0,
            max_value=10000000.0,
            value=float(default_price),
            step=100.0,
            help="Enter the base price before GST"
        )
        
        gst_rate = st.selectbox(
            "GST Rate",
            options=[5.0, 12.0, 18.0, 28.0],
            index=2,
            help="Select applicable GST rate for the product category"
        )
    
    with col_gst2:
        # Calculate GST
        gst_amount = base_price * (gst_rate / 100)
        final_price = base_price + gst_amount
        
        # Price breakdown HTML
        price_breakdown_html = f"""
        <div style="
            background: linear-gradient(135deg, #1e293b, #2d3748);
            border-radius: 12px; padding: 1.5rem;
            border: 2px solid #6366f1;
        ">
            <h4 style="color: #818cf8; margin: 0 0 1rem 0;">💰 Price Breakdown</h4>
            
            <div style="display: flex; justify-content: space-between; margin-bottom: 0.8rem; padding-bottom: 0.5rem; border-bottom: 1px solid #475569;">
                <span style="color: #94a3b8;">Base Price:</span>
                <span style="color: #e2e8f0; font-weight: bold;">₹{base_price:,.2f}</span>
            </div>
            
            <div style="display: flex; justify-content: space-between; margin-bottom: 0.8rem; padding-bottom: 0.5rem; border-bottom: 1px solid #475569;">
                <span style="color: #94a3b8;">GST ({gst_rate}%):</span>
                <span style="color: #fbbf24; font-weight: bold;">+ ₹{gst_amount:,.2f}</span>
            </div>
            
            <div style="display: flex; justify-content: space-between; margin-top: 1rem; padding-top: 0.8rem; border-top: 2px solid #6366f1;">
                <span style="color: #cbd5e1; font-size: 1.1rem;">Final Price:</span>
                <span style="color: #22c55e; font-size: 1.4rem; font-weight: bold;">₹{final_price:,.2f}</span>
            </div>
            
            <p style="color: #94a3b8; font-size: 0.85rem; margin-top: 1rem; margin-bottom: 0;">
                💡 <em>Bulk orders may qualify for lower GST rates in certain categories</em>
            </p>
        </div>
        """
        
        st.markdown(price_breakdown_html, unsafe_allow_html=True)

