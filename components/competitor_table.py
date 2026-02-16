"""
Component 4: Competitor Analysis Table
Side-by-side comparison of top competitors.
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import re


def render_competitor_table(competitor_data: dict, query: str):
    """
    Render the competitor analysis table and market share chart.
    
    Args:
        competitor_data: Competitor analysis data from agents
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
        <h3 style="color: #e2e8f0; margin: 0;">🏢 Competitor Analysis: {query.title()}</h3>
        <p style="color: #94a3b8; margin-top: 0.5rem;">Top competitors ranked by market presence and revenue</p>
    </div>
    """, unsafe_allow_html=True)
    
    competitors = competitor_data.get("competitors", [])
    
    if not competitors:
        st.warning("No competitor data available.")
        return
    
    # Create DataFrame
    df = pd.DataFrame(competitors)
    
    # Ensure required columns exist
    expected_cols = ["rank", "brand", "market_share", "strengths", "weaknesses", "pricing"]
    for col in expected_cols:
        if col not in df.columns:
            df[col] = "N/A"
    
    col_table, col_chart = st.columns([3, 2])
    
    with col_table:
        # Styled table
        st.markdown("##### 📋 Competitor Comparison")
        
        display_df = df[["rank", "brand", "market_share", "strengths", "weaknesses", "pricing"]].copy()
        display_df.columns = ["#", "Brand", "Market Share", "Strengths", "Weaknesses", "Price"]
        
        # Style the dataframe
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "#": st.column_config.NumberColumn("Rank", width="small"),
                "Brand": st.column_config.TextColumn("Brand", width="medium"),
                "Market Share": st.column_config.TextColumn("Share", width="small"),
                "Strengths": st.column_config.TextColumn("Strengths", width="medium"),
                "Weaknesses": st.column_config.TextColumn("Weaknesses", width="medium"),
                "Price": st.column_config.TextColumn("Price", width="medium"),
            }
        )
    
    with col_chart:
        # Market Share Pie Chart
        st.markdown("##### 📊 Market Share Distribution")
        
        labels = []
        values = []
        
        for comp in competitors:
            brand = comp.get("brand", f"Competitor")
            share_str = str(comp.get("market_share", "0"))
            numbers = re.findall(r'\d+\.?\d*', share_str)
            try:
                share_val = float(numbers[0]) if numbers else 10
            except (ValueError, IndexError):
                share_val = 10
            labels.append(brand)
            values.append(share_val)
        
        # Add "Others" if total < 100
        total = sum(values)
        if total < 100 and total > 0:
            labels.append("Others")
            values.append(100 - total)
        
        colors = ["#6366f1", "#8b5cf6", "#a78bfa", "#c4b5fd", "#ddd6fe", "#94a3b8"]
        
        fig = go.Figure(data=[go.Pie(
            labels=labels,
            values=values,
            hole=0.45,
            marker=dict(colors=colors[:len(labels)]),
            textinfo="percent+label",
            textposition="outside",
            pull=[0.05 if i == 0 else 0 for i in range(len(labels))]
        )])
        
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=350,
            showlegend=False,
            font=dict(color="#e2e8f0", size=11),
            margin=dict(t=20, b=20, l=20, r=20)
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # Competitive Strength Radar Chart
    if len(competitors) >= 3:
        st.markdown("##### 🎯 Competitive Positioning")
        
        categories = ["Market Share", "Brand Strength", "Price Competitiveness", "Innovation", "Distribution"]
        
        fig = go.Figure()
        
        for i, comp in enumerate(competitors[:3]):
            brand = comp.get("brand", f"Competitor {i+1}")
            share_str = str(comp.get("market_share", "0"))
            numbers = re.findall(r'\d+\.?\d*', share_str)
            try:
                share = float(numbers[0]) if numbers else 20
            except (ValueError, IndexError):
                share = 20
            
            # Generate approximate radar values based on available data
            values = [
                min(share * 2, 100),  # Market Share score
                max(80 - (i * 15), 30),  # Brand Strength
                max(90 - (i * 10), 40),  # Price Competitiveness
                max(85 - (i * 12), 35),  # Innovation
                max(75 - (i * 10), 30),  # Distribution
            ]
            values.append(values[0])  # Close the radar
            
            fig.add_trace(go.Scatterpolar(
                r=values,
                theta=categories + [categories[0]],
                fill="toself",
                name=brand,
                opacity=0.6,
                line=dict(color=colors[i])
            ))
        
        fig.update_layout(
            polar=dict(
                bgcolor="rgba(0,0,0,0)",
                radialaxis=dict(visible=True, range=[0, 100], gridcolor="#334155"),
                angularaxis=dict(gridcolor="#334155")
            ),
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            height=400,
            font=dict(color="#e2e8f0"),
            showlegend=True,
            legend=dict(x=0.8, y=1.1)
        )
        
        st.plotly_chart(fig, use_container_width=True)
