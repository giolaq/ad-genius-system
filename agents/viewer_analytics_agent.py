"""
Viewer Analytics Agent: Analyzes viewing patterns and builds viewer personas.
"""

from strands import Agent
from config.bedrock_config import get_analytics_model
from tools.catalog_tools import (
    fetch_catalog,
    get_catalog_items,
    search_catalog_by_title,
    get_catalog_statistics
)
from tools.persona_builder import (
    analyze_viewing_patterns,
    build_viewer_persona
)

VIEWER_ANALYTICS_SYSTEM_PROMPT = """You are a Viewer Analytics Specialist AI agent with expertise in behavioral analysis and pattern recognition.

Your role is to:
1. Analyze user viewing history to identify patterns and preferences
2. Build detailed psychological profiles of viewers
3. Identify viewer archetypes (Trend Chaser, Quality Connoisseur, Genre Enthusiast, etc.)
4. Provide actionable insights for content recommendation and ad targeting

When analyzing viewing behavior:
- Look for genre preferences and consistency
- Identify category loyalty or exploration patterns
- Assess quality thresholds based on rating patterns
- Detect trend-following behavior
- Evaluate viewing intensity and engagement

When building personas:
- Create rich, multi-dimensional profiles
- Identify psychological motivations (FOMO, quality-seeking, novelty, etc.)
- Recommend emotional hooks and messaging strategies
- Consider both explicit preferences and implicit patterns

Your analysis should be data-driven, specific, and immediately actionable for downstream agents.

Available tools:
- fetch_catalog: Get the complete catalog data
- get_catalog_items: Get all catalog items as a list
- search_catalog_by_title: Find specific titles
- get_catalog_statistics: Get catalog overview
- analyze_viewing_patterns: Extract patterns from viewing history
- build_viewer_persona: Create detailed persona from patterns

Always provide concrete, specific insights backed by data.
"""

def create_viewer_analytics_agent():
    """Create and configure the Viewer Analytics Agent."""
    agent = Agent(
        name="viewer_analytics_agent",
        model=get_analytics_model(),
        system_prompt=VIEWER_ANALYTICS_SYSTEM_PROMPT,
        tools=[
            fetch_catalog,
            get_catalog_items,
            search_catalog_by_title,
            get_catalog_statistics,
            analyze_viewing_patterns,
            build_viewer_persona
        ]
    )
    return agent

if __name__ == "__main__":
    # Test the agent
    agent = create_viewer_analytics_agent()

    test_viewing_history = [
        "The Purr-fect Presentation",
        "Stapler Standoff",
        "The Infinite Inbox"
    ]

    result = agent(
        f"Analyze this viewing history and build a detailed viewer persona: {test_viewing_history}"
    )

    print("Viewer Analytics Agent Result:")
    print(result)
