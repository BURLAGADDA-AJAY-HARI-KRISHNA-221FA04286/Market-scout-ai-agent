"""
What-If Simulator - Models strategic scenarios
Simulates impact of price changes, demand growth, and competitor moves.
"""

def simulate_scenarios(analysis_data: dict, query: str) -> dict:
    """
    Run predefined strategic scenarios.
    
    Returns:
    - price_scenarios: Impact of raising/lowering prices
    - market_scenarios: Impact of market growth/decline
    - competitor_scenarios: Impact of new competition
    """
    
    # Extract baseelines
    market = analysis_data.get("market_overview", {})
    competitors = analysis_data.get("competitors", {}).get("competitors", [])
    pricing = analysis_data.get("pricing", {})
    
    avg_price_str = pricing.get("average_price", "0")
    base_price = extract_price(avg_price_str)
    
    market_size_str = market.get("market_size", "0")
    base_market_value = extract_market_value(market_size_str)
    
    # Run simulations
    price_scenarios = run_price_simulation(base_price, competitors)
    market_scenarios = run_market_growth_simulation(base_market_value, market.get("growth_rate", "0%"))
    competitor_scenarios = run_competitor_simulation(competitors)
    
    return {
        "price_scenarios": price_scenarios,
        "market_scenarios": market_scenarios,
        "competitor_scenarios": competitor_scenarios
    }


def extract_price(price_str: str) -> float:
    """Extract numeric price from string"""
    import re
    try:
        # Remove currency symbols and commas
        clean = re.sub(r'[^\d.]', '', price_str)
        return float(clean) if clean else 0.0
    except (ValueError, TypeError):
        return 0.0


def extract_market_value(size_str: str) -> float:
    """Extract numeric market value"""
    import re
    try:
        # Simplistic extraction
        clean = re.sub(r'[^\d.]', '', size_str)
        return float(clean) if clean else 0.0
    except (ValueError, TypeError):
        return 0.0


def run_price_simulation(base_price: float, competitors: list) -> list:
    """Simulate impact of price changes on market share"""
    
    scenarios = []
    
    if base_price == 0:
        return []
    
    # Scene 1: Price Cut (-10%)
    cut_price = base_price * 0.9
    elasticity = 1.5  # Assumed price elasticity
    volume_increase = 10 * elasticity
    revenue_change = ((cut_price * (1 + volume_increase/100)) - base_price) / base_price * 100
    
    scenarios.append({
        "scenario": "Price Cut Strategy",
        "action": "Lower price by 10%",
        "new_price": f"{cut_price:,.0f}",
        "impact_volume": f"+{volume_increase:.1f}% volume",
        "impact_revenue": f"{revenue_change:+.1f}% revenue",
        "risk": "Price war initiation",
        "recommendation": "Use for market entry or gaining share"
    })
    
    # Scene 2: Premium Pricing (+15%)
    premium_price = base_price * 1.15
    elasticity_drop = 1.2
    volume_drop = 15 * elasticity_drop
    revenue_change_prem = ((premium_price * (1 - volume_drop/100)) - base_price) / base_price * 100
    
    scenarios.append({
        "scenario": "Premium Branding",
        "action": "Raise price by 15%",
        "new_price": f"{premium_price:,.0f}",
        "impact_volume": f"-{volume_drop:.1f}% volume",
        "impact_revenue": f"{revenue_change_prem:+.1f}% revenue",
        "risk": "Loss of price-sensitive customers",
        "recommendation": "Only viable with significant product differentiation"
    })
    
    return scenarios


def run_market_growth_simulation(base_value: float, growth_rate_str: str) -> list:
    """Simulate market size evolution"""
    import re
    
    # Extract growth rate using regex for robustness
    rate = 10.0  # Default 10%
    try:
        nums = re.findall(r'\d+\.?\d*', str(growth_rate_str))
        if nums:
            rate = float(nums[0])
    except (ValueError, IndexError):
        pass
    
    scenarios = []
    
    # Scene 1: Bull Case (Accelerated Growth)
    bull_rate = rate * 1.5
    val_y3 = base_value * ((1 + bull_rate/100) ** 3)
    
    scenarios.append({
        "scenario": "Bull Case (High Growth)",
        "assumption": f"Growth accelerates to {bull_rate:.1f}%",
        "market_size_y3": f"{val_y3:,.0f}",
        "implication": "Aggressive investment needed to capture share",
        "strategy": "Prioritize speed over efficiency"
    })
    
    # Scene 2: Bear Case (Stagnation)
    bear_rate = rate * 0.5
    val_y3_bear = base_value * ((1 + bear_rate/100) ** 3)
    
    scenarios.append({
        "scenario": "Bear Case (Slowdown)",
        "assumption": f"Growth slows to {bear_rate:.1f}%",
        "market_size_y3": f"{val_y3_bear:,.0f}",
        "implication": "Focus on profitability and retention",
        "strategy": "Consolidate position, cut costs"
    })
    
    return scenarios


def run_competitor_simulation(competitors: list) -> list:
    """Simulate competitive dynamics"""
    
    scenarios = []
    
    # Scene 1: Major Entrant
    scenarios.append({
        "scenario": "New Big Tech Entrant",
        "trigger": "Google/Amazon enters space",
        "impact": "CAC increases by 40-50%",
        "defensive_move": "Double down on niche/vertical focus",
        "survival_probability": "Medium-Low for generalists"
    })
    
    # Scene 2: Price War
    scenarios.append({
        "scenario": "Competitor Price War",
        "trigger": "Leader drops price by 20%",
        "impact": "Margins compress, weak players exit",
        "defensive_move": "Don't match price; add service value",
        "survival_probability": "High if differentiated"
    })
    
    return scenarios
