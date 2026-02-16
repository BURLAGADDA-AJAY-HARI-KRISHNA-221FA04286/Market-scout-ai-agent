"""
Component 7: Opportunity Radar
Actionable market opportunities with confidence scores.
"""
import streamlit as st
import plotly.graph_objects as go


def render_opportunity_radar(opportunity_data: dict, query: str):
    """Render the opportunity radar with confidence scores and details."""
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, #0f172a, #1a1a2e);
        border-radius: 12px; padding: 1.5rem;
        border: 1px solid #334155; margin-bottom: 1rem;
    ">
        <h3 style="color: #e2e8f0; margin: 0;">🎯 Opportunity Radar: {query.title()}</h3>
        <p style="color: #94a3b8; margin-top: 0.5rem;">AI-identified market opportunities ranked by confidence</p>
    </div>
    """, unsafe_allow_html=True)

    opportunities = opportunity_data.get("opportunities", [])
    if not opportunities:
        st.warning("No opportunity data available.")
        return

    # Confidence bar chart
    names = [o.get("title", "Opp") for o in opportunities]
    confs = [o.get("confidence", 50) for o in opportunities]
    colors = ["#22c55e" if c >= 80 else "#3b82f6" if c >= 60 else "#f59e0b" for c in confs]

    fig = go.Figure(go.Bar(
        x=confs, y=names, orientation='h',
        marker=dict(color=colors, line=dict(color="#1e1b4b", width=2)),
        text=[f"{c}%" for c in confs], textposition="auto",
        textfont=dict(color="white", size=14)
    ))
    fig.update_layout(
        title="Opportunity Confidence Scores",
        template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)", height=250,
        xaxis=dict(title="Confidence (%)", range=[0, 100], gridcolor="#334155"),
        yaxis=dict(gridcolor="#334155"), font=dict(color="#e2e8f0"),
        margin=dict(l=10, r=10, t=40, b=40)
    )
    st.plotly_chart(fig, use_container_width=True)

    # Opportunity Cards
    cols = st.columns(min(len(opportunities), 3))
    emojis = ["🥇", "🥈", "🥉"]
    grads = [
        "linear-gradient(135deg, #065f46, #047857)",
        "linear-gradient(135deg, #1e3a5f, #2563eb)",
        "linear-gradient(135deg, #78350f, #d97706)"
    ]

    for i, opp in enumerate(opportunities[:3]):
        with cols[i]:
            t = opp.get("title", f"Opportunity {i+1}")
            c = opp.get("confidence", 50)
            g = opp.get("gap", "N/A")
            r = opp.get("potential_revenue", "N/A")
            ns = opp.get("next_steps", "N/A")
            d = opp.get("description", "")

            st.markdown(f"""
            <div style="background: {grads[i]}; border-radius: 12px;
                padding: 1.2rem; border: 1px solid rgba(255,255,255,0.1);
                min-height: 320px;">
                <div style="display:flex;align-items:center;margin-bottom:0.8rem;">
                    <span style="font-size:1.5rem;">{emojis[i]}</span>
                    <span style="background:rgba(255,255,255,0.2);border-radius:12px;
                        padding:2px 10px;margin-left:auto;color:white;font-weight:bold;">
                        {c}%</span>
                </div>
                <h4 style="color:#f1f5f9;margin:0 0 0.5rem 0;">{t}</h4>
                <p style="color:rgba(255,255,255,0.8);font-size:0.85rem;">{d}</p>
                <div style="margin-bottom:0.5rem;">
                    <span style="color:rgba(255,255,255,0.6);font-size:0.8rem;">💡 Gap</span><br>
                    <span style="color:#f1f5f9;font-size:0.9rem;">{g}</span>
                </div>
                <div style="margin-bottom:0.5rem;">
                    <span style="color:rgba(255,255,255,0.6);font-size:0.8rem;">💰 Revenue</span><br>
                    <span style="color:#f1f5f9;font-size:0.9rem;">{r}</span>
                </div>
                <div style="background:rgba(255,255,255,0.1);border-radius:8px;padding:0.6rem;margin-top:0.5rem;">
                    <span style="color:rgba(255,255,255,0.6);font-size:0.75rem;">📋 Next Steps</span><br>
                    <span style="color:#f1f5f9;font-size:0.85rem;">{ns}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
