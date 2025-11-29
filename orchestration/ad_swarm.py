"""
AdGenius Swarm: Collaborative multi-agent system for ad generation.

This swarm allows agents to autonomously collaborate and hand off tasks
to generate personalized video ad campaigns.
"""

from strands.multiagent import Swarm
from config.bedrock_config import SWARM_CONFIG
from agents.viewer_analytics_agent import create_viewer_analytics_agent
from agents.content_recommender_agent import create_content_recommender_agent
from agents.ad_strategist_agent import create_ad_strategist_agent
from agents.prompt_generator_agent import create_prompt_generator_agent
from agents.video_generator_agent import create_video_generator_agent

class AdGeniusSwarm:
    """
    Collaborative swarm of specialized agents for ad generation.

    The swarm enables autonomous agent collaboration where:
    1. Analytics Agent analyzes viewing patterns
    2. Recommender Agent selects content
    3. Strategist Agent creates ad concepts
    4. Prompt Generator Agent produces final prompts
    5. Video Generator Agent creates actual videos (optional)

    Agents can dynamically hand off tasks and share context.
    """

    def __init__(self, enable_video_generation: bool = True, hooks: list = None):
        """
        Initialize the AdGenius Swarm with all specialized agents.

        Args:
            enable_video_generation: If True, includes video generation agent.
                                    If False, stops at prompt generation.
            hooks: Optional list of HookProvider instances for real-time updates.
        """
        # Create specialized agents
        self.analytics_agent = create_viewer_analytics_agent()
        self.recommender_agent = create_content_recommender_agent()
        self.strategist_agent = create_ad_strategist_agent()
        self.generator_agent = create_prompt_generator_agent()
        self.video_agent = create_video_generator_agent() if enable_video_generation else None

        # Build agent list
        agents = [
            self.analytics_agent,
            self.recommender_agent,
            self.strategist_agent,
            self.generator_agent
        ]

        if self.video_agent:
            agents.append(self.video_agent)

        # Create swarm config with hooks
        swarm_config = dict(SWARM_CONFIG)
        if hooks:
            swarm_config['hooks'] = hooks

        # Create the swarm
        self.swarm = Swarm(
            nodes=agents,
            entry_point=self.analytics_agent,  # Start with analytics
            **swarm_config
        )

        self.enable_video_generation = enable_video_generation

    def generate_ad_campaign(self, user_id: str, viewing_history: list) -> dict:
        """
        Generate a complete ad campaign using the swarm.

        Args:
            user_id: Unique identifier for the user
            viewing_history: List of titles the user has watched

        Returns:
            dict: Complete ad campaign with persona, recommendations, and prompts
        """
        video_instruction = """
5. Generate actual video files using Nova Reel from the final prompts
""" if self.enable_video_generation else ""

        video_collab = """
- Video Generator Agent: Create actual videos from the prompts using Nova Reel
""" if self.enable_video_generation else ""

        video_output = """
- Generated video URLs and metadata
""" if self.enable_video_generation else ""

        task = f"""
Generate a complete personalized video ad campaign for user {user_id}.

Viewing History: {viewing_history}

Your mission:
1. Analyze the viewing history to build a detailed viewer persona
2. Recommend the top 3 content items from the catalog that match the persona
3. Create creative ad concepts for each recommendation
4. Generate production-ready video prompts with A/B test variants{video_instruction}

Collaborate with your fellow agents:
- Analytics Agent: Build the persona first
- Recommender Agent: Use the persona to find perfect matches
- Strategist Agent: Design creative concepts aligned with persona psychology
- Generator Agent: Convert concepts into technical video prompts{video_collab}

Produce a comprehensive output including:
- Viewer persona summary
- Top 3 recommendations with affinity scores
- 3 creative ad concepts
- 3 production-ready video prompts with variants{video_output}
- Strategic recommendations for deployment

Work together and hand off tasks appropriately!
"""

        result = self.swarm(task)
        return result

    def quick_recommendation_ads(self, archetype: str, preferences: dict) -> dict:
        """
        Quick ad generation for known persona archetype.

        Args:
            archetype: Viewer archetype (Trend Chaser, Quality Connoisseur, etc.)
            preferences: Dict with genre, category preferences

        Returns:
            dict: Ad campaign for the archetype
        """
        task = f"""
Generate video ads for a known viewer archetype.

Archetype: {archetype}
Preferences: {preferences}

Skip the deep analysis and jump straight to:
1. Recommending content matching this archetype
2. Creating ad concepts aligned with archetype psychology
3. Generating video prompts

Recommender Agent should start, then hand off to Strategist, then Generator.
"""

        result = self.swarm(task)
        return result

def create_ad_swarm(enable_video_generation: bool = True, hooks: list = None):
    """
    Factory function to create an AdGenius Swarm.

    Args:
        enable_video_generation: If True, includes video generation with Nova Reel.
                                If False, stops at prompt generation.
        hooks: Optional list of HookProvider instances for real-time updates.

    Returns:
        AdGeniusSwarm instance
    """
    return AdGeniusSwarm(enable_video_generation=enable_video_generation, hooks=hooks)

if __name__ == "__main__":
    # Test the swarm
    print("Initializing AdGenius Swarm...")
    swarm = create_ad_swarm()

    print("\nTesting swarm with sample viewing history...")
    result = swarm.generate_ad_campaign(
        user_id="test_user_001",
        viewing_history=[
            "The Purr-fect Presentation",
            "Stapler Standoff",
            "The Infinite Inbox"
        ]
    )

    print("\n=== Swarm Result ===")
    print(result)
