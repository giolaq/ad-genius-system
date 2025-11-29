"""
AdGenius Main Orchestrator: Entry point for the AI-powered video ad generation system.

This module provides a unified interface to both orchestration patterns:
- Swarm Mode: Collaborative agent intelligence with autonomous handoffs
- Graph Mode: Structured pipeline with deterministic flow
"""

import json
from typing import Dict, List, Any, Optional
from orchestration.ad_swarm import create_ad_swarm
from orchestration.production_graph import create_production_graph

class AdGeniusOrchestrator:
    """
    Main orchestrator for the AdGenius system.

    Provides a unified interface to generate personalized video ad campaigns
    using either Swarm or Graph orchestration patterns, with optional video
    generation using Amazon Nova Reel.
    """

    def __init__(self, mode: str = "swarm", enable_video_generation: bool = True, hooks: list = None):
        """
        Initialize the AdGenius Orchestrator.

        Args:
            mode: Orchestration mode - "swarm" for collaborative agents,
                  "graph" for structured pipeline (default: "swarm")
            enable_video_generation: If True, generates actual videos using Nova Reel.
                                    If False, stops at prompt generation (default: True)
            hooks: Optional list of HookProvider instances for real-time updates (swarm only)
        """
        self.mode = mode
        self.enable_video_generation = enable_video_generation

        if mode == "swarm":
            print("Initializing AdGenius in Swarm Mode...")
            self.engine = create_ad_swarm(enable_video_generation=enable_video_generation, hooks=hooks)
        elif mode == "graph":
            print("Initializing AdGenius in Graph Mode...")
            self.engine = create_production_graph(enable_video_generation=enable_video_generation)
        else:
            raise ValueError(f"Unknown mode: {mode}. Use 'swarm' or 'graph'.")

        video_status = "WITH video generation" if enable_video_generation else "WITHOUT video generation"
        print(f"AdGenius ready in {mode.upper()} mode {video_status}!")

    def generate_ads_for_user(
        self,
        user_id: str,
        viewing_history: List[str],
        output_format: str = "json"
    ) -> Any:
        """
        Generate personalized video ad campaign for a user.

        Args:
            user_id: Unique user identifier
            viewing_history: List of titles the user has watched
            output_format: Output format - "json", "text", or "dict" (default: "json")

        Returns:
            Ad campaign in the specified format
        """
        print(f"\nGenerating ad campaign for user {user_id}...")
        print(f"Viewing history: {viewing_history}")

        if self.mode == "swarm":
            result = self.engine.generate_ad_campaign(user_id, viewing_history)
        else:
            result = self.engine.generate_ads(user_id, viewing_history)

        return self._format_output(result, output_format)

    def generate_for_archetype(
        self,
        archetype: str,
        preferences: Dict[str, Any],
        output_format: str = "json"
    ) -> Any:
        """
        Generate ads for a known viewer archetype.

        Args:
            archetype: Viewer archetype (Trend Chaser, Quality Connoisseur, etc.)
            preferences: Dict with genre/category preferences
            output_format: Output format (default: "json")

        Returns:
            Ad campaign in the specified format
        """
        print(f"\nGenerating ads for {archetype}...")
        print(f"Preferences: {preferences}")

        if self.mode == "swarm":
            result = self.engine.quick_recommendation_ads(archetype, preferences)
        else:
            # For graph mode, create synthetic viewing history
            synthetic_history = preferences.get("recent_watches", [])
            result = self.engine.generate_ads(
                user_id=f"archetype_{archetype.lower().replace(' ', '_')}",
                viewing_history=synthetic_history
            )

        return self._format_output(result, output_format)

    def batch_generate(
        self,
        users_data: List[Dict[str, Any]],
        output_format: str = "json"
    ) -> Any:
        """
        Generate ads for multiple users in batch.

        Args:
            users_data: List of dicts with user_id and viewing_history
            output_format: Output format (default: "json")

        Returns:
            List of ad campaigns in the specified format
        """
        print(f"\nBatch generating ads for {len(users_data)} users...")

        if self.mode == "graph":
            results = self.engine.batch_generate(users_data)
        else:
            # Swarm doesn't have native batch, so loop
            results = []
            for user_data in users_data:
                result = self.engine.generate_ad_campaign(
                    user_data["user_id"],
                    user_data["viewing_history"]
                )
                results.append({
                    "user_id": user_data["user_id"],
                    "campaign": result
                })

        return self._format_output(results, output_format)

    def switch_mode(self, mode: str):
        """
        Switch orchestration mode.

        Args:
            mode: New mode - "swarm" or "graph"
        """
        if mode not in ["swarm", "graph"]:
            raise ValueError(f"Unknown mode: {mode}. Use 'swarm' or 'graph'.")

        print(f"\nSwitching from {self.mode.upper()} to {mode.upper()} mode...")
        self.mode = mode

        if mode == "swarm":
            self.engine = create_ad_swarm()
        else:
            self.engine = create_production_graph()

        print(f"Now running in {mode.upper()} mode!")

    def _format_output(self, result: Any, output_format: str) -> Any:
        """Format the output according to the specified format."""
        if output_format == "json":
            if isinstance(result, str):
                return result
            return json.dumps(result, indent=2, default=str)
        elif output_format == "dict":
            if isinstance(result, str):
                try:
                    return json.loads(result)
                except:
                    return {"raw_result": result}
            return result
        else:  # text
            if isinstance(result, str):
                return result
            return str(result)

def main():
    """Main entry point with example usage."""
    print("=" * 70)
    print("AdGenius: AI-Powered Video Ad Generation System")
    print("=" * 70)

    # Example 1: Swarm Mode - Collaborative agents
    print("\n--- Example 1: Swarm Mode ---")
    orchestrator = AdGeniusOrchestrator(mode="swarm")

    result1 = orchestrator.generate_ads_for_user(
        user_id="demo_user_001",
        viewing_history=[
            "The Purr-fect Presentation",
            "Stapler Standoff",
            "The Infinite Inbox"
        ],
        output_format="text"
    )
    print("\nSwarm Result:")
    print(result1)

    # Example 2: Graph Mode - Structured pipeline
    print("\n\n--- Example 2: Graph Mode ---")
    orchestrator.switch_mode("graph")

    result2 = orchestrator.generate_ads_for_user(
        user_id="demo_user_002",
        viewing_history=[
            "Parking Perfection",
            "Parallel Parking Showdown"
        ],
        output_format="text"
    )
    print("\nGraph Result:")
    print(result2)

    # Example 3: Archetype-based generation
    print("\n\n--- Example 3: Archetype Generation ---")
    orchestrator.switch_mode("swarm")

    result3 = orchestrator.generate_for_archetype(
        archetype="Quality Connoisseur",
        preferences={
            "genre": "Comedy",
            "min_rating": 4.5,
            "recent_watches": ["The Infinite Inbox"]
        },
        output_format="text"
    )
    print("\nArchetype Result:")
    print(result3)

    print("\n" + "=" * 70)
    print("AdGenius demonstrations complete!")
    print("=" * 70)

if __name__ == "__main__":
    main()
