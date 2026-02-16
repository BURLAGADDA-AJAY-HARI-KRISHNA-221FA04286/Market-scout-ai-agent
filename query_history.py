"""
Query History Manager
Stores and retrieves past market research queries using local JSON.
"""
import json
import os
from datetime import datetime
from config import OUTPUT_DIR


HISTORY_FILE = os.path.join(OUTPUT_DIR, "query_history.json")


def load_history() -> list:
    """Load query history from JSON file."""
    if not os.path.exists(HISTORY_FILE):
        return []
    try:
        with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return []


def save_query(query: str, location: str, timeframe: str):
    """Save a new query to history."""
    history = load_history()
    
    # Check if query already exists
    for item in history:
        if item['query'].lower() == query.lower():
            item['last_used'] = datetime.now().isoformat()
            item['count'] = item.get('count', 1) + 1
            with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
                json.dump(history, f, indent=2)
            return
    
    # Add new query
    history.insert(0, {
        'query': query,
        'location': location,
        'timeframe': timeframe,
        'timestamp': datetime.now().isoformat(),
        'last_used': datetime.now().isoformat(),
        'count': 1
    })
    
    # Keep only last 20 queries
    history = history[:20]
    
    with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
        json.dump(history, f, indent=2)


def get_recent_queries(limit: int = 5) -> list:
    """Get most recent queries."""
    history = load_history()
    return history[:limit]


def get_favorites() -> list:
    """Get most frequently used queries."""
    history = load_history()
    sorted_history = sorted(history, key=lambda x: x.get('count', 0), reverse=True)
    return sorted_history[:5]


def clear_history():
    """Clear all query history."""
    if os.path.exists(HISTORY_FILE):
        os.remove(HISTORY_FILE)
