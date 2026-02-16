"""
Strategy Generator v3.0 — AI-Powered Business Strategy
Uses Gemini to generate data-grounded strategies based on actual analysis.
"""
import re
import json


def generate_business_strategy(analysis_data: dict, query: str) -> dict:
    """
    Generate comprehensive business strategy using Gemini AI + rule-based scoring.
    """
    from agents import get_gemini_json
    from config import CURRENCY_MAP

    location = analysis_data.get("metadata", {}).get("location", "India")
    currency = CURRENCY_MAP.get(location, "$")

    # --- RULE-BASED SCORING (objective metrics) ---
    market = analysis_data.get("market_overview", {})
    competitors = analysis_data.get("competitors", {}).get("competitors", [])
    pricing = analysis_data.get("pricing", {})
    sentiment = analysis_data.get("sentiment", {})

    # 1. Market Attractiveness Score (0-100)
    market_attract = _score_market_attractiveness(market, sentiment)

    # 2. Competition Intensity (0-100)
    comp_intensity = _score_competition(competitors)

    # 3. Entry Decision
    gap_score = max(0, market_attract - comp_intensity)
    if gap_score >= 40:
        entry_action = "ENTER NOW"
        risk_level = "LOW-MEDIUM"
    elif gap_score >= 20:
        entry_action = "ENTER WITH CAUTION"
        risk_level = "MEDIUM"
    elif gap_score >= 0:
        entry_action = "DELAY & MONITOR"
        risk_level = "MEDIUM-HIGH"
    else:
        entry_action = "AVOID"
        risk_level = "HIGH"

    confidence = min(95, 50 + abs(gap_score))

    # --- AI-GENERATED STRATEGY (Gemini call for specifics) ---
    strategy_prompt = f"""You are a top McKinsey strategy consultant.
Given these market facts for "{query}" in {location}:

Market Size: {market.get('market_size', 'N/A')}
Growth Rate: {market.get('growth_rate', 'N/A')}
Key Drivers: {json.dumps(market.get('key_drivers', []))}
Key Risks: {json.dumps(market.get('key_risks', []))}
Top Competitors: {json.dumps([c.get('brand','?') for c in competitors[:4]])}
Pricing Range: {pricing.get('price_range_low', 'N/A')} to {pricing.get('price_range_high', 'N/A')}
Sentiment Score: {sentiment.get('overall_score', 50)}/100

My scoring: Market Attractiveness={market_attract}/100, Competition={comp_intensity}/100
Recommended Action: {entry_action}

Generate SPECIFIC strategy recommendations. Return ONLY valid JSON:
{{
  "entry_timing": "Specific timing advice (e.g. 'Q2 2026 — after monsoon season')",
  "entry_reason": "3-4 sentence justification using the data above",
  "pricing_approach": "penetration/premium/value/freemium",
  "recommended_price": "{currency}XX range based on gap analysis",
  "pricing_positioning": "Where to position vs competitors",
  "pricing_rationale": "Why this price point works",
  "target_segment": "Specific customer segment",
  "target_characteristics": "Demographics, psychographics, behaviors",
  "target_size": "Estimated addressable audience",
  "differentiation_primary": "Primary differentiation angle",
  "differentiation_tagline": "Compelling brand tagline",
  "differentiation_features": ["feature1","feature2","feature3"],
  "gtm_channels": ["channel1","channel2","channel3"],
  "gtm_marketing": "Marketing strategy focus",
  "gtm_launch_markets": "Recommended launch markets/regions",
  "execution_30d": ["task1","task2","task3"],
  "execution_60d": ["task1","task2","task3"],
  "execution_90d": ["task1","task2","task3"],
  "revenue_year1": "{currency}XX",
  "revenue_year2": "{currency}XX",
  "revenue_year3": "{currency}XX",
  "action_summary": "2-3 sentence action plan for the CEO"
}}"""

    ai_strategy = get_gemini_json(strategy_prompt, temperature=0.4)

    # --- COMBINE into final output ---
    return {
        "entry_decision": {
            "action": entry_action,
            "reason": ai_strategy.get("entry_reason", f"Gap score: {gap_score}"),
            "timing": ai_strategy.get("entry_timing", "Analyze further"),
        },
        "market_attractiveness": market_attract,
        "competition_intensity": comp_intensity,
        "risk_level": risk_level,
        "confidence": confidence,
        "pricing_strategy": {
            "approach": ai_strategy.get("pricing_approach", "N/A"),
            "recommended_price": ai_strategy.get("recommended_price", "N/A"),
            "positioning": ai_strategy.get("pricing_positioning", "N/A"),
            "rationale": ai_strategy.get("pricing_rationale", "N/A"),
        },
        "target_segment": {
            "segment": ai_strategy.get("target_segment", "N/A"),
            "characteristics": ai_strategy.get("target_characteristics", "N/A"),
            "size": ai_strategy.get("target_size", "N/A"),
        },
        "differentiation": {
            "primary": ai_strategy.get("differentiation_primary", "N/A"),
            "tagline": ai_strategy.get("differentiation_tagline", "N/A"),
            "key_features": ai_strategy.get("differentiation_features", []),
        },
        "gtm_plan": {
            "channels": ai_strategy.get("gtm_channels", []),
            "marketing_focus": ai_strategy.get("gtm_marketing", "N/A"),
            "launch_markets": ai_strategy.get("gtm_launch_markets", "N/A"),
        },
        "execution_steps": [
            {"phase": "Days 1-30: Foundation", "tasks": ai_strategy.get("execution_30d", ["Research & validate"])},
            {"phase": "Days 31-60: Build", "tasks": ai_strategy.get("execution_60d", ["Develop & test"])},
            {"phase": "Days 61-90: Launch", "tasks": ai_strategy.get("execution_90d", ["Launch & iterate"])},
        ],
        "expected_revenue": {
            "year_1": ai_strategy.get("revenue_year1", "TBD"),
            "year_2": ai_strategy.get("revenue_year2", "TBD"),
            "year_3": ai_strategy.get("revenue_year3", "TBD"),
        },
        "action_summary": ai_strategy.get("action_summary", "Review detailed strategy within this report."),
    }


def _score_market_attractiveness(market: dict, sentiment: dict) -> int:
    """Score market attractiveness 0-100 based on available data."""
    score = 50  # Base

    # Growth rate analysis
    growth_str = str(market.get("growth_rate", ""))
    growth_nums = re.findall(r'\d+\.?\d*', growth_str)
    if growth_nums:
        try:
            growth = float(growth_nums[0])
            if growth >= 20:
                score += 25
            elif growth >= 10:
                score += 15
            elif growth >= 5:
                score += 5
            else:
                score -= 5
        except ValueError:
            pass

    # Market size
    size_str = str(market.get("market_size", "")).lower()
    if any(unit in size_str for unit in ["billion", "bn", "b"]):
        score += 10
    elif any(unit in size_str for unit in ["million", "mn", "m", "cr", "crore"]):
        score += 5

    # Sentiment boost
    sent_score = sentiment.get("overall_score", 50)
    if sent_score >= 70:
        score += 10
    elif sent_score >= 55:
        score += 5
    elif sent_score < 40:
        score -= 10

    # Drivers/Risks balance
    drivers = len(market.get("key_drivers", []))
    risks = len(market.get("key_risks", []))
    if drivers > risks:
        score += 5
    elif risks > drivers:
        score -= 5

    return max(0, min(100, score))


def _score_competition(competitors: list) -> int:
    """Score competition intensity 0-100."""
    score = 30  # Base

    num_comps = len(competitors)
    if num_comps >= 10:
        score += 40
    elif num_comps >= 5:
        score += 25
    elif num_comps >= 3:
        score += 15

    # Check for dominant player (>40% share)
    for comp in competitors:
        share_str = str(comp.get("market_share", "0"))
        nums = re.findall(r'\d+\.?\d*', share_str)
        if nums:
            try:
                share = float(nums[0])
                if share > 40:
                    score += 15  # Dominated market = harder

            except ValueError:
                pass

    return max(0, min(100, score))
