"""
Ad Production Pipeline: Structured graph workflow for deterministic ad generation.

This graph provides a structured, step-by-step approach to ad generation
with parallel processing where possible.
"""

from strands.multiagent import GraphBuilder
from config.bedrock_config import GRAPH_CONFIG
from agents.viewer_analytics_agent import create_viewer_analytics_agent
from agents.content_recommender_agent import create_content_recommender_agent
from agents.ad_strategist_agent import create_ad_strategist_agent
from agents.prompt_generator_agent import create_prompt_generator_agent
from agents.video_generator_agent import create_video_generator_agent

class AdProductionGraph:
    """
    Deterministic graph workflow for ad production.

    Pipeline stages:
    1. Analytics: Analyze viewing patterns and build persona
    2. Recommendation: Find top content matches
    3. Creative Strategy: Design ad concepts
    4. Prompt Generation: Create production-ready prompts
    5. Video Generation: Generate actual videos using Nova Reel
    """

    def __init__(self, enable_video_generation: bool = True):
        """
        Initialize the Ad Production Graph.

        Args:
            enable_video_generation: If True, includes video generation stage.
                                    If False, stops at prompt generation.
        """
        # Create specialized agents
        self.analytics_agent = create_viewer_analytics_agent()
        self.recommender_agent = create_content_recommender_agent()
        self.strategist_agent = create_ad_strategist_agent()
        self.generator_agent = create_prompt_generator_agent()
        self.video_agent = create_video_generator_agent() if enable_video_generation else None

        # Build the graph
        self.enable_video_generation = enable_video_generation
        self.graph = self._build_graph()

    def _build_graph(self):
        """Build the production graph with defined dependencies."""
        builder = GraphBuilder()

        # Add nodes
        builder.add_node(self.analytics_agent, "analytics")
        builder.add_node(self.recommender_agent, "recommendation")
        builder.add_node(self.strategist_agent, "creative_strategy")
        builder.add_node(self.generator_agent, "prompt_generation")

        # Add video generation node if enabled
        if self.enable_video_generation and self.video_agent:
            builder.add_node(self.video_agent, "video_generation")

        # Define edges (dependencies)
        builder.add_edge("analytics", "recommendation")
        builder.add_edge("recommendation", "creative_strategy")
        builder.add_edge("creative_strategy", "prompt_generation")

        # Add video generation edge if enabled
        if self.enable_video_generation and self.video_agent:
            builder.add_edge("prompt_generation", "video_generation")

        # Set entry point
        builder.set_entry_point("analytics")

        # Configure graph
        builder.set_max_node_executions(GRAPH_CONFIG["max_node_executions"])
        builder.set_execution_timeout(GRAPH_CONFIG["execution_timeout"])

        return builder.build()

    def generate_ads(self, user_id: str, viewing_history: list) -> dict:
        """
        Generate ads using the structured pipeline.

        Args:
            user_id: User identifier
            viewing_history: List of watched titles

        Returns:
            dict: Complete ad campaign from the pipeline
        """
        video_stage = """
Stage 5 - Video Generation:
Generate actual video files using Amazon Nova Reel from the prompts.
Use appropriate duration, resolution, and FPS settings for each ad.
Return video URLs and generation metadata.
""" if self.enable_video_generation else ""

        task = f"""
Generate video ads for user {user_id} using the structured pipeline.

Viewing History: {viewing_history}

Stage 1 - Analytics:
Build a comprehensive viewer persona from the viewing history.
Include archetype, preferences, quality threshold, and psychological profile.

Stage 2 - Recommendation:
Using the persona, identify the top 3 content recommendations from the catalog.
Calculate affinity scores and provide clear rationale.

Stage 3 - Creative Strategy:
Design 3 unique ad concepts for the recommendations.
Align creative approach with persona psychology.
Specify emotional hooks, visual style, and messaging.

Stage 4 - Prompt Generation:
Convert ad concepts into production-ready video generation prompts.
Generate A/B test variants for each prompt.
Include all technical specifications.
{video_stage}
Output a comprehensive campaign package ready for production.
"""

        result = self.graph(task)
        return result

    def batch_generate(self, users_data: list) -> list:
        """
        Generate ads for multiple users in batch.

        Args:
            users_data: List of dicts with user_id and viewing_history

        Returns:
            list: Ad campaigns for all users
        """
        results = []
        for user_data in users_data:
            result = self.generate_ads(
                user_id=user_data["user_id"],
                viewing_history=user_data["viewing_history"]
            )
            results.append({
                "user_id": user_data["user_id"],
                "campaign": result
            })
        return results

def create_production_graph(enable_video_generation: bool = True):
    """
    Factory function to create an Ad Production Graph.

    Args:
        enable_video_generation: If True, includes video generation with Nova Reel.
                                If False, stops at prompt generation.

    Returns:
        AdProductionGraph instance
    """
    return AdProductionGraph(enable_video_generation=enable_video_generation)

if __name__ == "__main__":
    # Test the graph
    print("Initializing Ad Production Graph...")
    graph = create_production_graph()

    print("\nTesting graph with sample data...")
    result = graph.generate_ads(
        user_id="test_user_002",
        viewing_history=[
            "The Purr-fect Presentation",
            "Stapler Standoff"
        ]
    )

    print("\n=== Graph Result ===")
    print(result)

    print("\n\nTesting batch generation...")
    batch_results = graph.batch_generate([
        {
            "user_id": "user_003",
            "viewing_history": ["The Infinite Inbox"]
        },
        {
            "user_id": "user_004",
            "viewing_history": ["Parking Perfection", "Parallel Parking Showdown"]
        }
    ])

    print("\n=== Batch Results ===")
    for result in batch_results:
        print(f"\nUser {result['user_id']}:")
        print(result["campaign"])
