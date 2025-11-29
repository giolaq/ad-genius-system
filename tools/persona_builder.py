"""
Tools for building viewer personas based on viewing patterns.
"""

import json
from typing import Dict, List, Any
from collections import Counter
from strands import tool

@tool
def analyze_viewing_patterns(viewing_history: List[str]) -> str:
    """
    Analyze a user's viewing history to extract patterns.

    Args:
        viewing_history: List of movie/show titles the user has watched

    Returns:
        JSON string with viewing pattern analysis including genres, categories,
        rating preferences, and viewing intensity.
    """
    from config.bedrock_config import CATALOG_URL
    from tools.catalog_tools import _fetch_catalog

    try:
        catalog = _fetch_catalog(CATALOG_URL)
        items = catalog.get("items", [])

        # Build lookup dict
        items_dict = {item["title"]: item for item in items}

        # Find watched items
        watched_items = [items_dict[title] for title in viewing_history if title in items_dict]

        if not watched_items:
            return json.dumps({"error": "None of the viewing history matches catalog items"})

        # Extract patterns
        genres = []
        categories = []
        ratings = []
        trending_watched = 0

        for item in watched_items:
            genres.extend(item.get("genres", []))
            categories.append(item.get("category", ""))
            ratings.append(item.get("rating_stars", 0))
            if item.get("trending", False):
                trending_watched += 1

        genre_counts = Counter(genres)
        category_counts = Counter(categories)

        analysis = {
            "total_watched": len(watched_items),
            "watched_titles": [item["title"] for item in watched_items],
            "favorite_genres": dict(genre_counts.most_common(5)),
            "top_genre": genre_counts.most_common(1)[0] if genre_counts else ("None", 0),
            "favorite_categories": dict(category_counts.most_common(3)),
            "top_category": category_counts.most_common(1)[0] if category_counts else ("None", 0),
            "average_rating_watched": sum(ratings) / len(ratings) if ratings else 0,
            "min_rating_watched": min(ratings) if ratings else 0,
            "max_rating_watched": max(ratings) if ratings else 0,
            "trending_affinity": trending_watched / len(watched_items) if watched_items else 0,
            "genre_diversity": len(genre_counts),
            "category_diversity": len(category_counts),
            "is_genre_focused": len(genre_counts) <= 2,
            "is_category_loyal": len(category_counts) <= 2,
            "is_trend_follower": trending_watched / len(watched_items) > 0.5 if watched_items else False,
            "is_quality_seeker": (sum(ratings) / len(ratings)) >= 4.3 if ratings else False
        }

        return json.dumps(analysis, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Failed to analyze patterns: {str(e)}"})

@tool
def build_viewer_persona(viewing_pattern_analysis: str) -> str:
    """
    Build a detailed viewer persona from viewing pattern analysis.

    Args:
        viewing_pattern_analysis: JSON string from analyze_viewing_patterns

    Returns:
        JSON string with detailed persona including archetype, preferences,
        psychological profile, and targeting recommendations.
    """
    try:
        patterns = json.loads(viewing_pattern_analysis)

        if "error" in patterns:
            return viewing_pattern_analysis

        # Determine archetype
        archetype = "General Viewer"
        if patterns.get("is_trend_follower"):
            archetype = "Trend Chaser"
        elif patterns.get("is_quality_seeker"):
            archetype = "Quality Connoisseur"
        elif patterns.get("is_genre_focused"):
            archetype = "Genre Enthusiast"
        elif patterns.get("genre_diversity", 0) >= 4:
            archetype = "Genre Hopper"
        elif patterns.get("is_category_loyal"):
            archetype = "Category Devotee"

        # Build persona description
        top_genre = patterns.get("top_genre", ["Unknown", 0])[0]
        top_category = patterns.get("top_category", ["Unknown", 0])[0]

        persona = {
            "archetype": archetype,
            "primary_interest": top_genre,
            "favorite_category": top_category,
            "viewing_intensity": patterns.get("total_watched", 0),
            "quality_threshold": patterns.get("average_rating_watched", 0),
            "trend_sensitivity": patterns.get("trending_affinity", 0),
            "exploration_factor": patterns.get("genre_diversity", 0) / 10.0,  # Normalized
            "psychological_profile": {
                "seeks_novelty": patterns.get("genre_diversity", 0) >= 4,
                "seeks_quality": patterns.get("is_quality_seeker", False),
                "follows_crowds": patterns.get("is_trend_follower", False),
                "habit_driven": patterns.get("is_category_loyal", False),
                "specialist": patterns.get("is_genre_focused", False)
            },
            "targeting_recommendations": {
                "emotional_hooks": [],
                "ad_style": "",
                "messaging_tone": ""
            }
        }

        # Add targeting recommendations based on archetype
        if archetype == "Trend Chaser":
            persona["targeting_recommendations"]["emotional_hooks"] = [
                "FOMO (Fear of Missing Out)",
                "Social proof",
                "Urgency"
            ]
            persona["targeting_recommendations"]["ad_style"] = "Fast-paced, energetic, trending badges"
            persona["targeting_recommendations"]["messaging_tone"] = "Urgent, exclusive, popular"

        elif archetype == "Quality Connoisseur":
            persona["targeting_recommendations"]["emotional_hooks"] = [
                "Excellence",
                "Sophistication",
                "Critical acclaim"
            ]
            persona["targeting_recommendations"]["ad_style"] = "Cinematic, premium, elegant"
            persona["targeting_recommendations"]["messaging_tone"] = "Refined, authoritative, prestigious"

        elif archetype == "Genre Enthusiast":
            persona["targeting_recommendations"]["emotional_hooks"] = [
                "Deep expertise",
                "More of what you love",
                "Genre mastery"
            ]
            persona["targeting_recommendations"]["ad_style"] = "Genre-specific aesthetics, immersive"
            persona["targeting_recommendations"]["messaging_tone"] = "Insider, knowledgeable, passionate"

        elif archetype == "Genre Hopper":
            persona["targeting_recommendations"]["emotional_hooks"] = [
                "Variety",
                "Discovery",
                "Cross-genre appeal"
            ]
            persona["targeting_recommendations"]["ad_style"] = "Dynamic, multi-genre mashup, surprising"
            persona["targeting_recommendations"]["messaging_tone"] = "Adventurous, eclectic, curious"

        else:
            persona["targeting_recommendations"]["emotional_hooks"] = [
                "Entertainment value",
                "Proven quality",
                "Broad appeal"
            ]
            persona["targeting_recommendations"]["ad_style"] = "Balanced, accessible, friendly"
            persona["targeting_recommendations"]["messaging_tone"] = "Welcoming, straightforward, engaging"

        return json.dumps(persona, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Failed to build persona: {str(e)}"})

@tool
def calculate_content_affinity(persona: str, content_item: str) -> str:
    """
    Calculate affinity score between a viewer persona and a content item.

    Args:
        persona: JSON string containing viewer persona
        content_item: JSON string containing a catalog item

    Returns:
        JSON string with affinity score (0-100) and detailed reasoning.
    """
    try:
        persona_data = json.loads(persona)
        item_data = json.loads(content_item)

        if "error" in persona_data or "error" in item_data:
            return json.dumps({"error": "Invalid input data"})

        score = 0.0
        reasons = []

        # Genre match (30 points max)
        primary_interest = persona_data.get("primary_interest", "")
        item_genres = item_data.get("genres", [])
        if primary_interest in item_genres:
            genre_score = 30
            score += genre_score
            reasons.append(f"+{genre_score} points: Matches primary interest '{primary_interest}'")

        # Category match (20 points max)
        favorite_category = persona_data.get("favorite_category", "")
        if item_data.get("category") == favorite_category:
            category_score = 20
            score += category_score
            reasons.append(f"+{category_score} points: Matches favorite category '{favorite_category}'")

        # Quality match (25 points max)
        quality_threshold = persona_data.get("quality_threshold", 0)
        item_rating = item_data.get("rating_stars", 0)
        if item_rating >= quality_threshold:
            quality_score = min(25, (item_rating - quality_threshold) * 20)
            score += quality_score
            reasons.append(f"+{quality_score:.1f} points: Meets quality threshold ({item_rating:.1f} stars)")

        # Trending match (15 points max)
        trend_sensitivity = persona_data.get("trend_sensitivity", 0)
        if item_data.get("trending", False) and trend_sensitivity > 0.3:
            trending_score = 15 * trend_sensitivity
            score += trending_score
            reasons.append(f"+{trending_score:.1f} points: Trending content matches trend affinity")

        # Novelty factor (10 points max) - for explorers
        psychological = persona_data.get("psychological_profile", {})
        if psychological.get("seeks_novelty", False):
            novelty_score = 10
            score += novelty_score
            reasons.append(f"+{novelty_score} points: New content appeals to explorer mindset")

        result = {
            "affinity_score": round(score, 2),
            "max_score": 100,
            "percentage": round((score / 100) * 100, 1),
            "recommendation_strength": "High" if score >= 60 else "Medium" if score >= 40 else "Low",
            "content_title": item_data.get("title", "Unknown"),
            "reasons": reasons
        }

        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Failed to calculate affinity: {str(e)}"})
