"""
Component 8: Export & Share
PDF report generation, CSV export, and download functionality.
"""
import streamlit as st
import json
import os
import io
from datetime import datetime
from config import OUTPUT_DIR


def render_export_section(report_data: dict, query: str):
    """Render export options: PDF, CSV, JSON downloads."""
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, #0f172a, #1a1a2e);
        border-radius: 12px; padding: 1.5rem;
        border: 1px solid #334155; margin-bottom: 1rem;
    ">
        <h3 style="color: #e2e8f0; margin: 0;">📥 Export & Download Report</h3>
        <p style="color: #94a3b8; margin-top: 0.5rem;">Download your market research in multiple formats</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    # --- PDF Export ---
    with col1:
        st.markdown("""
        <div style="background:#1e293b;border-radius:12px;padding:1.2rem;text-align:center;
            border:1px solid #334155;">
            <span style="font-size:2rem;">📄</span>
            <h4 style="color:#e2e8f0;">PDF Report</h4>
            <p style="color:#94a3b8;font-size:0.85rem;">Executive summary with charts</p>
        </div>
        """, unsafe_allow_html=True)
        pdf_bytes = generate_pdf_report(report_data, query)
        if pdf_bytes:
            st.download_button(
                "⬇️ Download PDF", data=pdf_bytes,
                file_name=f"market_scout_{query.replace(' ', '_')}.pdf",
                mime="application/pdf", use_container_width=True, key="dl_pdf"
            )

    # --- CSV Export ---
    with col2:
        st.markdown("""
        <div style="background:#1e293b;border-radius:12px;padding:1.2rem;text-align:center;
            border:1px solid #334155;">
            <span style="font-size:2rem;">📊</span>
            <h4 style="color:#e2e8f0;">CSV Data</h4>
            <p style="color:#94a3b8;font-size:0.85rem;">Raw data for spreadsheets</p>
        </div>
        """, unsafe_allow_html=True)
        csv_data = generate_csv_data(report_data)
        st.download_button(
            "⬇️ Download CSV", data=csv_data,
            file_name=f"market_scout_{query.replace(' ', '_')}.csv",
            mime="text/csv", use_container_width=True, key="dl_csv"
        )

    # --- JSON Export ---
    with col3:
        st.markdown("""
        <div style="background:#1e293b;border-radius:12px;padding:1.2rem;text-align:center;
            border:1px solid #334155;">
            <span style="font-size:2rem;">🔗</span>
            <h4 style="color:#e2e8f0;">JSON Data</h4>
            <p style="color:#94a3b8;font-size:0.85rem;">Full structured data</p>
        </div>
        """, unsafe_allow_html=True)
        json_str = json.dumps(report_data, indent=2, default=str)
        st.download_button(
            "⬇️ Download JSON", data=json_str,
            file_name=f"market_scout_{query.replace(' ', '_')}.json",
            mime="application/json", use_container_width=True, key="dl_json"
        )


def generate_pdf_report(report_data: dict, query: str) -> bytes:
    """Generate a PDF report using ReportLab."""
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.colors import HexColor
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, Table,
            TableStyle, PageBreak
        )
        from reportlab.lib.units import inch
        from reportlab.lib.enums import TA_CENTER, TA_LEFT
    except ImportError:
        st.warning("ReportLab not installed. Run: pip install reportlab")
        return None

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
        topMargin=0.75*inch, bottomMargin=0.75*inch)
    styles = getSampleStyleSheet()
    elements = []

    # Custom styles
    title_style = ParagraphStyle('CustomTitle', parent=styles['Title'],
        fontSize=22, textColor=HexColor('#1e1b4b'), spaceAfter=20)
    heading_style = ParagraphStyle('CustomHeading', parent=styles['Heading2'],
        fontSize=14, textColor=HexColor('#4338ca'), spaceAfter=10, spaceBefore=15)
    body_style = ParagraphStyle('CustomBody', parent=styles['Normal'],
        fontSize=10, leading=14, spaceAfter=8)

    # Title Page
    elements.append(Spacer(1, 1.5*inch))
    elements.append(Paragraph("Market Scout Agent", title_style))
    elements.append(Paragraph(f"Market Research Report: {query.title()}", heading_style))
    now = datetime.now().strftime("%B %d, %Y %H:%M")
    elements.append(Paragraph(f"Generated: {now}", body_style))
    loc = report_data.get("metadata", {}).get("location", "")
    tf = report_data.get("metadata", {}).get("timeframe", "")
    elements.append(Paragraph(f"Location: {loc} | Timeframe: {tf}", body_style))
    elements.append(Spacer(1, 0.5*inch))

    # Executive Summary
    elements.append(Paragraph("Executive Summary", heading_style))
    summary = report_data.get("executive_summary", "No summary available.")
    for para in summary.split("\n"):
        if para.strip():
            clean = para.replace("**", "").replace("*", "")
            elements.append(Paragraph(clean, body_style))
    elements.append(Spacer(1, 0.3*inch))

    # Market Overview
    mo = report_data.get("market_overview", {})
    elements.append(Paragraph("Market Overview", heading_style))
    elements.append(Paragraph(f"Market Size: {mo.get('market_size','N/A')}", body_style))
    elements.append(Paragraph(f"Growth Rate: {mo.get('growth_rate','N/A')}", body_style))
    elements.append(Paragraph(f"TAM: {mo.get('tam','N/A')} | SAM: {mo.get('sam','N/A')} | SOM: {mo.get('som','N/A')}", body_style))

    for d in mo.get("key_drivers", []):
        elements.append(Paragraph(f"  • Driver: {d}", body_style))
    for r in mo.get("key_risks", []):
        elements.append(Paragraph(f"  • Risk: {r}", body_style))
    elements.append(Spacer(1, 0.3*inch))

    # Competitor Table
    comps = report_data.get("competitors", {}).get("competitors", [])
    if comps:
        elements.append(Paragraph("Competitor Analysis", heading_style))
        table_data = [["Rank", "Brand", "Share", "Strengths", "Weaknesses", "Price"]]
        for c in comps[:5]:
            table_data.append([
                str(c.get("rank", "")), c.get("brand", ""),
                c.get("market_share", ""), c.get("strengths", ""),
                c.get("weaknesses", ""), c.get("pricing", "")
            ])
        t = Table(table_data, colWidths=[0.4*inch, 1*inch, 0.6*inch, 1.3*inch, 1.3*inch, 0.8*inch])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HexColor('#4338ca')),
            ('TEXTCOLOR', (0, 0), (-1, 0), HexColor('#ffffff')),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, HexColor('#cbd5e1')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [HexColor('#f8fafc'), HexColor('#e2e8f0')]),
        ]))
        elements.append(t)
        elements.append(Spacer(1, 0.3*inch))

    # Sentiment
    sent = report_data.get("sentiment", {})
    elements.append(Paragraph("Sentiment Analysis", heading_style))
    elements.append(Paragraph(
        f"Overall: {sent.get('overall_score','N/A')}/100 ({sent.get('sentiment_label','N/A')})", body_style))
    elements.append(Paragraph(
        f"News: {sent.get('news_score','N/A')} | Social: {sent.get('social_score','N/A')} | Reviews: {sent.get('review_score','N/A')}/5", body_style))

    # Footer
    elements.append(Spacer(1, 0.5*inch))
    elements.append(Paragraph("Generated by Market Scout Agent — Powered by Gemini AI",
        ParagraphStyle('Footer', parent=body_style, fontSize=8, textColor=HexColor('#94a3b8'), alignment=TA_CENTER)))

    doc.build(elements)
    return buffer.getvalue()


def generate_csv_data(report_data: dict) -> str:
    """Generate CSV string from report data."""
    import csv
    output = io.StringIO()
    writer = csv.writer(output)

    # Competitor data
    writer.writerow(["=== Competitor Analysis ==="])
    writer.writerow(["Rank", "Brand", "Market Share", "Strengths", "Weaknesses", "Pricing"])
    for c in report_data.get("competitors", {}).get("competitors", []):
        writer.writerow([c.get("rank",""), c.get("brand",""), c.get("market_share",""),
                         c.get("strengths",""), c.get("weaknesses",""), c.get("pricing","")])

    writer.writerow([])
    writer.writerow(["=== Market Overview ==="])
    mo = report_data.get("market_overview", {})
    writer.writerow(["Market Size", mo.get("market_size", "")])
    writer.writerow(["Growth Rate", mo.get("growth_rate", "")])
    writer.writerow(["TAM", mo.get("tam", "")])
    writer.writerow(["SAM", mo.get("sam", "")])
    writer.writerow(["SOM", mo.get("som", "")])

    writer.writerow([])
    writer.writerow(["=== Pricing Intelligence ==="])
    pr = report_data.get("pricing", {})
    writer.writerow(["Low Price", pr.get("price_range_low", "")])
    writer.writerow(["High Price", pr.get("price_range_high", "")])
    writer.writerow(["Avg Price", pr.get("average_price", "")])
    writer.writerow(["Recommended", pr.get("recommended_entry_price", "")])

    writer.writerow([])
    writer.writerow(["=== Sentiment ==="])
    s = report_data.get("sentiment", {})
    writer.writerow(["Overall Score", s.get("overall_score", "")])
    writer.writerow(["News Score", s.get("news_score", "")])
    writer.writerow(["Social Score", s.get("social_score", "")])
    writer.writerow(["Review Score", s.get("review_score", "")])

    return output.getvalue()


def generate_simple_pdf(competitor_name: str, markdown_content: str) -> bytes:
    """Generate a PDF for Simple Mode competitor scout results."""
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.colors import HexColor
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from reportlab.lib.units import inch
        from reportlab.lib.enums import TA_CENTER
    except ImportError:
        return None

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
        topMargin=0.75*inch, bottomMargin=0.75*inch)
    styles = getSampleStyleSheet()
    elements = []

    # Title
    title_style = ParagraphStyle('CustomTitle', parent=styles['Title'],
        fontSize=20, textColor=HexColor('#1e1b4b'), spaceAfter=20)
    elements.append(Paragraph(f"Competitor Scout: {competitor_name}", title_style))
    
    # Metadata
    date_str = datetime.now().strftime("%B %d, %Y")
    meta_style = ParagraphStyle('Meta', parent=styles['Normal'], fontSize=10, textColor=HexColor('#64748b'))
    elements.append(Paragraph(f"Generated: {date_str} | Mode: Simple Scout", meta_style))
    elements.append(Spacer(1, 0.5*inch))
    
    # Clean markdown for PDF
    # Simple markdown-to-text conversion for PDF
    clean_lines = []
    
    lines = markdown_content.split('\\n') 
    if len(lines) < 2: # Fix for raw newline char if passed as one block
        lines = markdown_content.split('\n')

    # Content body
    body_style = ParagraphStyle('Body', parent=styles['Normal'], fontSize=11, leading=16, spaceAfter=8)
    h_style = ParagraphStyle('SubHead', parent=styles['Heading3'], fontSize=12, textColor=HexColor('#4338ca'), spaceBefore=10)

    for line in lines:
        line = line.strip()
        if not line:
            clean_lines.append(Spacer(1, 0.1*inch))
            continue
            
        if line.startswith('###') or line.startswith('**') or line.isupper():
             # Headers / Bold logic (simplistic)
             clean_text = line.replace('#','').replace('*','')
             clean_lines.append(Paragraph(clean_text, h_style))
        elif line.startswith('- ') or line.startswith('1. ') or line.startswith('* '):
            # List items
            clean_text = line.replace('- ','').replace('1. ','').replace('* ','').replace('**','')
            # Using bullet char
            clean_lines.append(Paragraph(f"• {clean_text}", body_style))
        else:
            # Normal text
            clean_text = line.replace('**','')
            clean_lines.append(Paragraph(clean_text, body_style))

    elements.extend(clean_lines)
    
    # Footer
    elements.append(Spacer(1, 1*inch))
    footer_style = ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8, textColor=HexColor('#94a3b8'), alignment=TA_CENTER)
    elements.append(Paragraph("Market Scout Agent - Competitor Intelligence Brief", footer_style))

    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()
