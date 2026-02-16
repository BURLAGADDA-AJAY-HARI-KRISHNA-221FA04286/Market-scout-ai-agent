"""
Component 9: Live Stock Prices
Displays real-time stock prices for companies in the market.
"""
import streamlit as st
import plotly.graph_objects as go


def render_stock_prices(stock_data: dict, query: str):
    """
    Render live stock prices for relevant companies.
    
    Args:
        stock_data: Stock price data from get_live_stock_prices()
        query: Original search query
    """
    if not stock_data or "error" in stock_data:
        st.info("💹 No stock data available for this market.")
        return
    
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, #0f172a, #1a1a2e);
        border-radius: 12px; padding: 1.5rem;
        border: 1px solid #334155; margin-bottom: 1rem;
    ">
        <h3 style="color: #e2e8f0; margin: 0;">💹 Live Stock Prices: {query.title()}</h3>
        <p style="color: #94a3b8; margin-top: 0.5rem;">Real-time market data for related companies</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Stock price cards
    valid_stocks = {k: v for k, v in stock_data.items() if v.get("status") == "live"}
    
    if not valid_stocks:
        st.warning("📉 No live stock data available for companies in this market.")
        return
    
    cols = st.columns(min(len(valid_stocks), 4))
    
    for idx, (company, data) in enumerate(valid_stocks.items()):
        col_idx = idx % len(cols)
        with cols[col_idx]:
            price = data.get("price", "N/A")
            change = data.get("change", "0%")
            change_val = data.get("change_value", 0)
            symbol = data.get("symbol", "")
            
            # Color based on change
            if change_val > 0:
                color = "#22c55e"
                arrow = "📈"
            elif change_val < 0:
                color = "#ef4444"
                arrow = "📉"
            else:
                color = "#94a3b8"
                arrow = "➡️"
            
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, #1e293b, #334155);
                border-radius: 12px; padding: 1.2rem;
                border: 2px solid {color}; margin-bottom: 1rem;
                min-height: 140px;
            ">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="font-size: 1.2rem;">{arrow}</span>
                    <span style="color: #94a3b8; font-size: 0.75rem;">{symbol}</span>
                </div>
                <h4 style="color: #e2e8f0; margin: 0.5rem 0; font-size: 1rem;">{company}</h4>
                <div style="font-size: 1.8rem; font-weight: bold; color: {color}; margin: 0.5rem 0;">
                    {price}
                </div>
                <div style="
                    background: rgba(255,255,255,0.1);
                    border-radius: 8px; padding: 0.4rem;
                    text-align: center; font-size: 0.9rem;
                    color: {color}; font-weight: 600;
                ">
                    {change}
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # Stock performance chart
    st.markdown("##### 📊 Stock Performance Comparison")
    
    companies = list(valid_stocks.keys())
    changes = [valid_stocks[c].get("change_value", 0) for c in companies]
    colors_chart = ["#22c55e" if c > 0 else "#ef4444" if c < 0 else "#94a3b8" for c in changes]
    
    fig = go.Figure(go.Bar(
        x=companies,
        y=changes,
        marker=dict(
            color=colors_chart,
            line=dict(color="#1e1b4b", width=2)
        ),
        text=[f"{c:+.2f}%" for c in changes],
        textposition="auto",
        textfont=dict(color="white", size=13)
    ))
    
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=300,
        xaxis=dict(title="Company", gridcolor="#334155"),
        yaxis=dict(title="Change (%)", gridcolor="#334155", zeroline=True, zerolinecolor="#64748b"),
        font=dict(color="#e2e8f0"),
        margin=dict(l=20, r=20, t=20, b=20)
    )
    
    st.plotly_chart(fig, use_container_width=True)
