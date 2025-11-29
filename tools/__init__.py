"""
AdGenius Tool Library

Provides reusable tools for agents including:
- Catalog operations (fetch, search, filter)
- Persona building (analyze patterns, build profiles, calculate affinity)
- Prompt generation (templates, custom prompts, A/B variants)
"""

from tools.catalog_tools import (
    fetch_catalog,
    get_catalog_items,
    search_catalog_by_title,
    filter_catalog_by_category,
    get_trending_items,
    filter_by_genres,
    get_high_rated_items,
    get_catalog_statistics
)

from tools.persona_builder import (
    analyze_viewing_patterns,
    build_viewer_persona,
    calculate_content_affinity
)

from tools.prompt_templates import (
    generate_video_prompt,
    create_custom_video_prompt,
    generate_ab_test_variants
)

__all__ = [
    # Catalog tools
    "fetch_catalog",
    "get_catalog_items",
    "search_catalog_by_title",
    "filter_catalog_by_category",
    "get_trending_items",
    "filter_by_genres",
    "get_high_rated_items",
    "get_catalog_statistics",
    # Persona tools
    "analyze_viewing_patterns",
    "build_viewer_persona",
    "calculate_content_affinity",
    # Prompt tools
    "generate_video_prompt",
    "create_custom_video_prompt",
    "generate_ab_test_variants"
]
