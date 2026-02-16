"""
Market Gap Detector v3.0 — AI-Powered Opportunity Intelligence
Calculates Gap Score = Demand Score - Competitor Density
Uses Gemini for gap identification + rule-based scoring.
"""
import re
import json


def detect_market_gaps(analysis_data: dict, query: str) -> dict:
    """
    Identify market gaps and underserved opportunities.
    Hybrid approach: rule-based scoring + AI gap identification.
    """
    from agents import get_gemini_json
    from config import CURRENCY_MAP

    location = analysis_data.get("metadata", {}).get("location", "India")
    currency = CURRENCY_MAP.get(location, "$")

    market = analysis_data.get("market_overview", {})
    competitors = analysis_data.get("competitors", {}).get("competitors", [])
    pricing = analysis_data.get("pricing", {})
    sentiment = analysis_data.get("sentiment", {})

    # --- SCORING ---
    demand_score = _calc_demand_score(market, sentiment)
    comp_density = _calc_competitor_density(competitors)
    gap_score = max(0, min(100, demand_score - comp_density + 50))

    # Interpretation
    if gap_score >= 70:
        interpretation = {
            "level": "🟢 HIGH OPPORTUNITY",
            "description": "Strong demand with relatively low competition — ideal for new entrants.",
            "recommendation": "Move fast — this window may close within 12-18 months.",
        }
    elif gap_score >= 50:
        interpretation = {
            "level": "🟡 MODERATE OPPORTUNITY",
            "description": "Decent demand but meaningful competition exists.",
            "recommendation": "Differentiation is key — find a niche angle before entering.",
        }
    elif gap_score >= 30:
        interpretation = {
            "level": "🟠 LIMITED OPPORTUNITY",
            "description": "Market is fairly saturated with established players.",
            "recommendation": "Only enter with a disruptive innovation or radically lower cost structure.",
        }
    else:
        interpretation = {
            "level": "🔴 LOW OPPORTUNITY",
            "description": "Highly competitive with limited room for new players.",
            "recommendation": "Look for adjacent markets or acquisition opportunities instead.",
        }

    # --- AI GAP IDENTIFICATION ---
    gap_prompt = f"""You are a market opportunity analyst.
For "{query}" in {location}:

Market Size: {market.get('market_size', 'N/A')}
Growth: {market.get('growth_rate', 'N/A')}
Top Competitors: {json.dumps([c.get('brand','?') for c in competitors[:5]])}
Pricing: {pricing.get('price_range_low', 'N/A')} to {pricing.get('price_range_high', 'N/A')}
Price Segments: {json.dumps(pricing.get('price_segments', []))}
Sentiment: {sentiment.get('overall_score', 50)}/100

Return ONLY valid JSON with specific, actionable gaps:
{{
  "top_gaps": [
    {{"rank":1, "title":"Specific gap", "description":"Details", "revenue_potential":"{currency}XX", "confidence":85, "difficulty":"Low/Medium/High", "next_steps":["step1","step2"]}},
    {{"rank":2, "title":"Specific gap", "description":"Details", "revenue_potential":"{currency}XX", "confidence":70, "difficulty":"Medium", "next_steps":["step1","step2"]}},
    {{"rank":3, "title":"Specific gap", "description":"Details", "revenue_potential":"{currency}XX", "confidence":60, "difficulty":"Medium", "next_steps":["step1","step2"]}}
  ],
  "price_band_gaps": [
    {{"segment":"Under {currency}XX", "opportunity":"What's missing", "gap_size":"Large/Medium/Small"}}
  ],
  "location_gaps": [
    {{"location":"City/Region", "gap_reason":"Why underserved"}}
  ],
  "feature_gaps": [
    {{"feature":"Missing feature", "opportunity":"How to exploit it"}}
  ],
  "weak_competitors": [
    {{"competitor":"Name from list above", "weakness":"Specific weakness", "attack_strategy":"How to exploit"}}
  ]
}}"""

    ai_gaps = get_gemini_json(gap_prompt, temperature=0.4)

    return {
        "overall_gap_score": gap_score,
        "demand_score": demand_score,
        "competitor_density": comp_density,
        "interpretation": interpretation,
        "top_gaps": ai_gaps.get("top_gaps", []),
        "price_band_gaps": ai_gaps.get("price_band_gaps", []),
        "location_gaps": ai_gaps.get("location_gaps", []),
        "feature_gaps": ai_gaps.get("feature_gaps", []),
        "weak_competitors": ai_gaps.get("weak_competitors", []),
    }


def _calc_demand_score(market: dict, sentiment: dict) -> int:
    """Score demand strength 0-100."""
    score = 40

    growth_str = str(market.get("growth_rate", ""))
    nums = re.findall(r'\d+\.?\d*', growth_str)
    if nums:
        try:
            g = float(nums[0])
            if g >= 25:
                score += 30
            elif g >= 15:
                score += 20
            elif g >= 8:
                score += 10
        except ValueError:
            pass

    size_str = str(market.get("market_size", "")).lower()
    if any(u in size_str for u in ["billion", "bn"]):
        score += 15
    elif any(u in size_str for u in ["million", "mn", "cr"]):
        score += 8

    sent = sentiment.get("overall_score", 50)
    if sent >= 70:
        score += 10
    elif sent <= 35:
        score -= 10

    return max(0, min(100, score))


def _calc_competitor_density(competitors: list) -> int:
    """Score competitor density 0-100 (higher = more crowded)."""
    n = len(competitors)
    if n >= 8:
        score = 75
    elif n >= 5:
        score = 55
    elif n >= 3:
        score = 40
    else:
        score = 20

    # Dominant player penalty
    for c in competitors:
        share_str = str(c.get("market_share", "0"))
        nums = re.findall(r'\d+\.?\d*', share_str)
        if nums:
            try:
                if float(nums[0]) > 35:
                    score += 10
            except ValueError:
                pass

    return max(0, min(100, score))
