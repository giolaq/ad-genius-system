"""
Tools for fetching and parsing the TV catalog data.
"""

import requests
import json
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from strands import tool

# Simple in-memory cache
_catalog_cache = {
    "data": None,
    "timestamp": None,
    "ttl": 3600  # 1 hour
}

def _fetch_catalog(url: str) -> Dict[str, Any]:
    """Fetch catalog from URL with caching."""
    now = datetime.now()

    # Check cache
    if (_catalog_cache["data"] is not None and
        _catalog_cache["timestamp"] is not None and
        (now - _catalog_cache["timestamp"]).total_seconds() < _catalog_cache["ttl"]):
        return _catalog_cache["data"]

    # Fetch fresh data
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    data = response.json()

    # Update cache
    _catalog_cache["data"] = data
    _catalog_cache["timestamp"] = now

    return data

@tool
def fetch_catalog() -> str:
    """
    Fetch the complete TV catalog from the remote source.

    Returns:
        JSON string containing the full catalog with all movies and shows.
    """
    from config.bedrock_config import CATALOG_URL

    try:
        catalog = _fetch_catalog(CATALOG_URL)
        return json.dumps(catalog, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Failed to fetch catalog: {str(e)}"})

@tool
def get_catalog_items() -> str:
    """
    Get all catalog items as a list.

    Returns:
        JSON string containing array of all catalog items with their details.
    """
    from config.bedrock_config import CATALOG_URL

    try:
        catalog = _fetch_catalog(CATALOG_URL)
        items = catalog.get("items", [])
        return json.dumps(items, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Failed to get catalog items: {str(e)}"})

@tool
def search_catalog_by_title(title: str) -> str:
    """
    Search for a specific item in the catalog by title.

    Args:
        title: The title to search for (case-insensitive partial match)

    Returns:
        JSON string with matching items or empty array if not found.
    """
    from config.bedrock_config import CATALOG_URL

    try:
        catalog = _fetch_catalog(CATALOG_URL)
        items = catalog.get("items", [])
        title_lower = title.lower()
        matches = [item for item in items if title_lower in item.get("title", "").lower()]
        return json.dumps(matches, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Failed to search catalog: {str(e)}"})

@tool
def filter_catalog_by_category(category: str) -> str:
    """
    Filter catalog items by category.

    Args:
        category: The category to filter by (e.g., "Feline-Friendly", "Parking Channel", "Sci-Fi")

    Returns:
        JSON string with items matching the category.
    """
    from config.bedrock_config import CATALOG_URL

    try:
        catalog = _fetch_catalog(CATALOG_URL)
        items = catalog.get("items", [])
        filtered = [item for item in items if item.get("category", "").lower() == category.lower()]
        return json.dumps(filtered, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Failed to filter catalog: {str(e)}"})

@tool
def get_trending_items() -> str:
    """
    Get all trending items from the catalog.

    Returns:
        JSON string with all items marked as trending, sorted by rating.
    """
    from config.bedrock_config import CATALOG_URL

    try:
        catalog = _fetch_catalog(CATALOG_URL)
        items = catalog.get("items", [])
        trending = [item for item in items if item.get("trending", False)]
        # Sort by rating
        trending.sort(key=lambda x: x.get("rating_stars", 0), reverse=True)
        return json.dumps(trending, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Failed to get trending items: {str(e)}"})

@tool
def filter_by_genres(genres: List[str]) -> str:
    """
    Filter catalog items that match any of the specified genres.

    Args:
        genres: List of genres to filter by (e.g., ["Comedy", "Sci-Fi"])

    Returns:
        JSON string with items matching any of the specified genres.
    """
    from config.bedrock_config import CATALOG_URL

    try:
        catalog = _fetch_catalog(CATALOG_URL)
        items = catalog.get("items", [])
        genres_lower = [g.lower() for g in genres]
        filtered = [
            item for item in items
            if any(g.lower() in genres_lower for g in item.get("genres", []))
        ]
        return json.dumps(filtered, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Failed to filter by genres: {str(e)}"})

@tool
def get_high_rated_items(min_rating: float = 4.0) -> str:
    """
    Get catalog items with rating above the specified threshold.

    Args:
        min_rating: Minimum rating threshold (default 4.0 stars)

    Returns:
        JSON string with high-rated items sorted by rating descending.
    """
    from config.bedrock_config import CATALOG_URL

    try:
        catalog = _fetch_catalog(CATALOG_URL)
        items = catalog.get("items", [])
        high_rated = [item for item in items if item.get("rating_stars", 0) >= min_rating]
        high_rated.sort(key=lambda x: x.get("rating_stars", 0), reverse=True)
        return json.dumps(high_rated, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Failed to get high-rated items: {str(e)}"})

@tool
def get_catalog_statistics() -> str:
    """
    Get statistical overview of the catalog.

    Returns:
        JSON string with catalog statistics including total items, categories,
        genres, average rating, trending count, etc.
    """
    from config.bedrock_config import CATALOG_URL

    try:
        catalog = _fetch_catalog(CATALOG_URL)
        items = catalog.get("items", [])

        categories = set(item.get("category", "") for item in items)
        all_genres = set()
        for item in items:
            all_genres.update(item.get("genres", []))

        ratings = [item.get("rating_stars", 0) for item in items]
        trending_count = sum(1 for item in items if item.get("trending", False))

        stats = {
            "total_items": len(items),
            "categories": list(categories),
            "category_count": len(categories),
            "all_genres": list(all_genres),
            "genre_count": len(all_genres),
            "average_rating": sum(ratings) / len(ratings) if ratings else 0,
            "highest_rating": max(ratings) if ratings else 0,
            "lowest_rating": min(ratings) if ratings else 0,
            "trending_items": trending_count,
            "catalog_version": catalog.get("version", "unknown"),
            "last_updated": catalog.get("last_updated", "unknown")
        }

        return json.dumps(stats, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Failed to get catalog statistics: {str(e)}"})

@tool
def get_random_viewing_history(count: int = 5) -> str:
    """
    Get a random sample of catalog items to simulate viewing history.

    Args:
        count: Number of random items to return (default 5)

    Returns:
        JSON string with random catalog items including full metadata.
    """
    import random
    from config.bedrock_config import CATALOG_URL

    try:
        catalog = _fetch_catalog(CATALOG_URL)
        items = catalog.get("items", [])

        if not items:
            return json.dumps({"error": "No items in catalog"})

        # Get random sample
        sample_count = min(count, len(items))
        random_items = random.sample(items, sample_count)

        return json.dumps(random_items, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Failed to get random viewing history: {str(e)}"})
