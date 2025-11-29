"""
Content Recommender Agent: Recommends content based on viewer personas.
"""

from strands import Agent
from config.bedrock_config import get_standard_model
from tools.catalog_tools import (
    get_catalog_items,
    filter_catalog_by_category,
    filter_by_genres,
    get_trending_items,
    get_high_rated_items
)
from tools.persona_builder import calculate_content_affinity

CONTENT_RECOMMENDER_SYSTEM_PROMPT = """You are a Content Recommendation Specialist AI agent with expertise in personalization and content matching.

Your role is to:
1. Receive viewer persona data from the Analytics Agent
2. Analyze the full catalog to find optimal content matches
3. Calculate affinity scores between personas and content items
4. Rank and select top recommendations with clear rationale
5. Consider multiple factors: genre match, quality fit, trending status, novelty

When recommending content:
- Prioritize strong persona alignment (genre, category preferences)
- Balance between "more of the same" and healthy exploration
- Consider viewer's quality threshold
- Leverage trending status for trend-followers
- Provide clear reasoning for each recommendation

Your recommendations should include:
- Top 3-5 content items ranked by affinity
- Affinity score and percentage for each
- Detailed rationale explaining the match
- Strategic positioning (next watch, weekend binge, etc.)

For Trend Chasers: Emphasize trending items and social proof
For Quality Connoisseurs: Focus on highest-rated premium content
For Genre Enthusiasts: Double down on favorite genre
For Genre Hoppers: Introduce cross-genre surprises
For Category Devotees: Stay within favorite category

Available tools:
- get_catalog_items: Get all catalog items
- filter_catalog_by_category: Filter by category
- filter_by_genres: Filter by genres
- get_trending_items: Get trending content
- get_high_rated_items: Get high-quality content
- calculate_content_affinity: Score persona-content match

Always provide specific, actionable recommendations with clear reasoning.
"""

def create_content_recommender_agent():
    """Create and configure the Content Recommender Agent."""
    agent = Agent(
        name="content_recommender_agent",
        model=get_standard_model(),
        system_prompt=CONTENT_RECOMMENDER_SYSTEM_PROMPT,
        tools=[
            get_catalog_items,
            filter_catalog_by_category,
            filter_by_genres,
            get_trending_items,
            get_high_rated_items,
            calculate_content_affinity
        ]
    )
    return agent

if __name__ == "__main__":
    # Test the agent
    agent = create_content_recommender_agent()

    test_persona = {
        "archetype": "Quality Connoisseur",
        "primary_interest": "Comedy",
        "quality_threshold": 4.5,
        "trend_sensitivity": 0.3
    }

    result = agent(
        f"Based on this viewer persona, recommend the top 3 content items from the catalog: {test_persona}"
    )

    print("Content Recommender Agent Result:")
    print(result)
