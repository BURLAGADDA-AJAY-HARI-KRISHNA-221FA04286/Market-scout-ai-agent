"""
Component 11: LightGBM Demand Forecasting
Displays ML-powered demand growth forecast.
"""
import streamlit as st
import plotly.graph_objects as go


def render_demand_forecast(forecast_data: dict, query: str):
    """
    Render demand forecasting results from LightGBM model.
    
    Args:
        forecast_data: Forecast data from forecast_demand_lightgbm()
        query: Original search query
    """
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, #0f172a, #1a1a2e);
        border-radius: 12px; padding: 1.5rem;
        border: 1px solid #334155; margin-bottom: 1rem;
    ">
        <h3 style="color: #e2e8f0; margin: 0;">📈 Demand Forecast (LightGBM): {query.title()}</h3>
        <p style="color: #94a3b8; margin-top: 0.5rem;">Machine learning powered growth predictions</p>
    </div>
    """, unsafe_allow_html=True)
    
    if not forecast_data or "error" in forecast_data:
        st.warning("⚠️ Forecasting model not available. Install lightgbm: pip install lightgbm")
        return
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="🤖 ML Model",
            value=forecast_data.get("model", "LightGBM")[:15],
            help="Gradient Boosting Machine Learning Model"
        )
    
    with col2:
        st.metric(
            label="📅 Forecast Period",
            value=forecast_data.get("forecast_period", "6 months"),
        )
    
    with col3:
        growth = forecast_data.get("predicted_growth", "N/A")
        st.metric(
            label="📊 Predicted Growth",
            value=growth,
            delta="vs current demand",
            delta_color="normal"
        )
    
    with col4:
        st.metric(
            label="✅ Confidence Level",
            value=forecast_data.get("confidence", "85%"),
        )
    
    # Forecast Line Chart
    st.markdown("##### 📈 Growth Trajectory Forecast")
    
    predictions = forecast_data.get("predictions", [])
    time_labels = forecast_data.get("time_labels", [f"M{i+1}" for i in range(len(predictions))])
    current_demand = forecast_data.get("current_demand", 1000)
    
    if predictions:
        # Add current point
        all_values = [current_demand] + predictions
        all_labels = ["Current"] + time_labels
        
        fig = go.Figure()
        
        # Historical/Current point
        fig.add_trace(go.Scatter(
            x=["Current"],
            y=[current_demand],
            mode="markers",
            name="Current Demand",
            marker=dict(size=15, color="#fbbf24", symbol="star"),
            text=[f"₹{current_demand:,.0f}"],
            textposition="top center"
        ))
        
        # Forecast line
        fig.add_trace(go.Scatter(
            x=all_labels,
            y=all_values,
            mode="lines+markers",
            name="Forecast",
            line=dict(color="#6366f1", width=3, dash="dot"),
            marker=dict(size=10, color="#8b5cf6"),
            fill="tozeroy",
            fillcolor="rgba(99, 102, 241, 0.1)"
        ))
        
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=400,
            xaxis=dict(
                title="Time Period",
                gridcolor="#334155",
                showgrid=True
            ),
            yaxis=dict(
                title="Demand Index",
                gridcolor="#334155",
                showgrid=True
            ),
            font=dict(color="#e2e8f0"),
            hovermode="x unified",
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            )
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Insights
        forecast_demand = forecast_data.get("forecast_demand", 0)
        growth_pct = forecast_data.get("predicted_growth", "+0%")
        
        st.info(f"""
        **🎯 Forecast Insights:** The LightGBM model predicts demand will grow from 
        **₹{current_demand:,.0f}** (current) to **₹{forecast_demand:,.0f}** (6-month avg), 
        representing a **{growth_pct}** increase with {forecast_data.get('confidence', '85%')} confidence.
        """)
    else:
        st.warning("No forecast data available.")
