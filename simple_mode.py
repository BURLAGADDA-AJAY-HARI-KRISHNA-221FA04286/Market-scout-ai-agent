"""
Simple Mode v3.1 — Competitor Intelligence Scout (INDUSTRY GRADE)
Tracks NEW technical features released by a competitor in the last 7 days.
STRICT EXECUTION PIPELINE: Plan → Search → Scrape → Validate → Extract → Summarize

Improvements over v3.0:
  • Rate-limited Serper calls (avoids burning API quota)
  • Reduced from 7 to 4 search queries (more focused, less wasteful)
  • Better scraping with fallback strategies
  • Gemini 2.5 Flash powered analysis
  • Structured output with confidence scores
"""

import requests
import time
import datetime
from bs4 import BeautifulSoup
from tools import search_serper
from agents import get_gemini_response


def run_competitor_scout(competitor_name: str) -> dict:
    """
    Run the industry-grade competitor scout pipeline.
    Optimized: 4 focused searches instead of 7 (saves API calls).
    """

    # --- STEP 1: Search Planning (targeted queries) ---
    today = datetime.datetime.now()
    cutoff = today - datetime.timedelta(days=7)

    # Reduced to 4 high-signal queries (was 6+1 = 7 Serper calls)
    queries = [
        f'"{competitor_name}" new feature release {today.strftime("%B %Y")}',
        f'"{competitor_name}" product launch announcement changelog {today.year}',
        f'site:{competitor_name.lower().replace(" ", "")}.com blog product update release',
        f'"{competitor_name}" API update changelog press release',
    ]

    # --- STEP 2: Web Search (with dedup + rate limiting via tools.py) ---
    valid_links = []
    seen_urls = set()

    for q in queries:
        try:
            # search_serper has built-in rate limiting via SERPER_DELAY
            results = search_serper(q, num_results=8)
            for item in results.get("organic", []):
                link = item.get("link", "")
                if link and link not in seen_urls:
                    seen_urls.add(link)
                    valid_links.append({
                        "title": item.get("title", ""),
                        "link": link,
                        "snippet": item.get("snippet", ""),
                        "date": item.get("date", ""),
                    })
        except Exception:
            continue

    # Also get serper news for the competitor (1 additional call)
    try:
        news_results = search_serper(
            f'"{competitor_name}" new features product update',
            search_type="news", num_results=10,
        )
        for item in news_results.get("news", []):
            link = item.get("link", "")
            if link and link not in seen_urls:
                seen_urls.add(link)
                valid_links.append({
                    "title": item.get("title", ""),
                    "link": link,
                    "snippet": item.get("snippet", ""),
                    "date": item.get("date", ""),
                })
    except Exception:
        pass

    # --- STEP 3: Scraping with retry & fallback ---
    scraped_content = []

    headers = {
        'User-Agent': (
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
            'AppleWebKit/537.36 (KHTML, like Gecko) '
            'Chrome/120.0.0.0 Safari/537.36'
        ),
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
    }

    for item in valid_links[:10]:  # Reduced from 12 to 10
        url = item['link']
        for attempt in range(2):
            try:
                response = requests.get(url, headers=headers, timeout=8)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, 'html.parser')

                    # Remove noise elements
                    for tag in soup(["script", "style", "nav", "footer",
                                     "header", "aside", "iframe"]):
                        tag.decompose()

                    # Extract main content (prioritize article/main tags)
                    main_content = soup.find('article') or soup.find('main') or soup.find('body')
                    text = main_content.get_text(separator=' ', strip=True)[:4000] if main_content else ""

                    if len(text) > 100:  # Only keep meaningful content
                        scraped_content.append(
                            f"SOURCE: {url}\n"
                            f"TITLE: {item['title']}\n"
                            f"SNIPPET_DATE: {item.get('date', 'Unknown')}\n"
                            f"CONTENT: {text}\n"
                            f"---"
                        )
                    break
                elif response.status_code == 429:
                    time.sleep(3)
                else:
                    break
            except Exception:
                if attempt == 0:
                    time.sleep(1)
                continue

    # --- Fallback: Use snippets if scraping failed ---
    if len(scraped_content) < 3:
        for item in valid_links[:15]:
            if item.get('snippet'):
                scraped_content.append(
                    f"SOURCE: {item['link']}\n"
                    f"TITLE: {item['title']}\n"
                    f"SNIPPET_DATE: {item.get('date', 'Unknown')}\n"
                    f"CONTENT (snippet only): {item['snippet']}\n"
                    f"---"
                )

    if not scraped_content:
        return {
            "competitor": competitor_name,
            "raw_response": (
                f"## No Recent Updates Found\n\n"
                f"We searched multiple sources for **{competitor_name}** but could not find "
                f"accessible content about recent technical features.\n\n"
                f"**Suggestions:**\n"
                f"- Try the full company name (e.g., 'Stripe Inc' instead of 'Stripe')\n"
                f"- Check if the company has a public blog or changelog\n"
                f"- Try the Advanced mode for broader market analysis"
            ),
            "source_count": 0,
        }

    # --- STEP 4-6: AI-powered extraction & validation (1 Gemini call) ---
    today_str = today.strftime("%Y-%m-%d")
    cutoff_str = cutoff.strftime("%Y-%m-%d")

    prompt = f"""ROLE: Senior Competitor Intelligence Analyst
TARGET COMPANY: {competitor_name}
CURRENT DATE: {today_str}
ANALYSIS WINDOW: {cutoff_str} to {today_str} (last 7 days)

TASK: Extract and summarize ONLY new technical features, product updates, API changes, or version releases from {competitor_name} within the last 7 days.

STRICT RULES:
1. TIMEFRAME: Only include features/updates released between {cutoff_str} and {today_str}.
2. CONTENT FILTER: Only technical features, API updates, integrations, new products, version releases.
3. EXCLUDE: Marketing campaigns, funding rounds, hiring, partnerships (unless they introduced a new product feature), future roadmaps, old updates.
4. DATE VALIDATION: If an article has no clear date within the 7-day window, mark it as "Date Unverified" but still include if content seems very recent.
5. SOURCES: Always reference the source URL.

RAW CONTENT FROM {len(scraped_content)} SOURCES:
{"".join(scraped_content[:8])}

OUTPUT FORMAT (use clean Markdown):

## {competitor_name} — Technical Intelligence Brief
**Analysis Period:** {cutoff.strftime("%B %d")} – {today.strftime("%B %d, %Y")}
**Sources Analyzed:** {len(scraped_content)}

### Executive Summary
<2-3 sentences summarizing the technical activity level>

### New Technical Features & Updates

#### 1. <Feature/Update Name>
- **What:** <Clear technical description>
- **Impact:** <Business/technical significance>
- **Release Date:** <Date or "Date Unverified">
- **Source:** <URL>

#### 2. <Feature/Update Name>
...

### Competitive Implications
<1-2 sentences on what this means for competitors>

---
If absolutely NO verifiable features were found in the last 7 days, output:

## {competitor_name} — Technical Intelligence Brief
**Analysis Period:** {cutoff.strftime("%B %d")} – {today.strftime("%B %d, %Y")}

### No Confirmed Technical Updates

No new technical features or product updates were confirmed within the last 7 days for {competitor_name}.

**Possible Reasons:**
- The company may be in a quiet development phase
- Updates may be behind private/enterprise channels
- Blog/changelog may not be publicly accessible

**Recommendation:** Check {competitor_name}'s official blog, developer documentation, or GitHub for the latest updates.
"""

    # Single Gemini call for the analysis
    response = get_gemini_response(prompt, temperature=0.1)

    return {
        "competitor": competitor_name,
        "raw_response": response,
        "source_count": len(scraped_content),
        "links_found": len(valid_links),
        "analysis_window": f"{cutoff_str} to {today_str}",
    }
