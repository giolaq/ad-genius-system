"""
Sample runs demonstrating all AdGenius use cases.

This module provides ready-to-run examples for each of the four main use cases:
1. The Cat Comedy Converter
2. The Trend Chaser
3. The Genre Hopper
4. The Rating Snob
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import AdGeniusOrchestrator

def print_separator(title: str):
    """Print a nice separator for readability."""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80 + "\n")

def use_case_1_cat_comedy_converter(enable_video_generation=False, mode="swarm"):
    """
    Use Case 1: The Cat Comedy Converter

    Scenario: User binge-watches cat-themed workplace comedies.
    Expected: Generate ads for similar Feline-Friendly content with emotional
              hooks about finding their next laugh.
    """
    print_separator("USE CASE 1: The Cat Comedy Converter")

    print("Scenario: User loves cat-themed workplace comedies")
    print("Watching: The Purr-fect Presentation, Stapler Standoff")
    print("Expected Ad Style: Warm, funny, 'more of what you love' messaging")
    print(f"Mode: {mode.upper()} | Video Generation: {'ON' if enable_video_generation else 'OFF'}\n")

    orchestrator = AdGeniusOrchestrator(
        mode=mode,
        enable_video_generation=enable_video_generation
    )

    result = orchestrator.generate_ads_for_user(
        user_id="cat_comedy_fan_001",
        viewing_history=[
            "The Purr-fect Presentation",
            "Stapler Standoff",
            "The Coffee Cup Conspiracy"
        ],
        output_format="text"
    )

    print(result)
    return result

def use_case_2_trend_chaser(enable_video_generation=False, mode="graph"):
    """
    Use Case 2: The Trend Chaser

    Scenario: User only watches trending content.
    Expected: Fast-paced ads with trending badges, FOMO messaging,
              "everyone's watching" social proof.
    """
    print_separator("USE CASE 2: The Trend Chaser")

    print("Scenario: User follows trending content religiously")
    print("Watching: Multiple trending shows across different genres")
    print("Expected Ad Style: Fast, urgent, trending badges, FOMO hooks")
    print(f"Mode: {mode.upper()} | Video Generation: {'ON' if enable_video_generation else 'OFF'}\n")

    orchestrator = AdGeniusOrchestrator(
        mode=mode,
        enable_video_generation=enable_video_generation
    )

    result = orchestrator.generate_ads_for_user(
        user_id="trend_follower_002",
        viewing_history=[
            "The Infinite Inbox",
            "Parking Perfection",
            "The Long Hallway"
        ],
        output_format="text"
    )

    print(result)
    return result

def use_case_3_genre_hopper(enable_video_generation=False, mode="swarm"):
    """
    Use Case 3: The Genre Hopper

    Scenario: User watches diverse genres - Sci-Fi, Comedy, Reality.
    Expected: Split-screen or mashup ads showing genre variety,
              "why choose one" messaging, cross-genre appeal.
    """
    print_separator("USE CASE 3: The Genre Hopper")

    print("Scenario: User explores multiple genres")
    print("Watching: Sci-Fi, Comedy, Reality shows - very diverse tastes")
    print("Expected Ad Style: Multi-genre mashup, split-screen, variety appeal")
    print(f"Mode: {mode.upper()} | Video Generation: {'ON' if enable_video_generation else 'OFF'}\n")

    orchestrator = AdGeniusOrchestrator(
        mode=mode,
        enable_video_generation=enable_video_generation
    )

    result = orchestrator.generate_ads_for_user(
        user_id="genre_explorer_003",
        viewing_history=[
            "The Void Stares Back",  # Sci-Fi
            "The Purr-fect Presentation",  # Comedy
            "Parking Perfection",  # Reality
            "The Interview Special"  # Documentary
        ],
        output_format="text"
    )

    print(result)
    return result

def use_case_4_rating_snob(enable_video_generation=False, mode="graph"):
    """
    Use Case 4: The Rating Snob

    Scenario: User only watches 4.5+ star content.
    Expected: Premium cinematic ads, quality messaging, critical acclaim,
              "excellence recognizes excellence" tone.
    """
    print_separator("USE CASE 4: The Rating Snob")

    print("Scenario: User only watches highest-rated premium content")
    print("Watching: Only 4.5+ star shows - quality over quantity")
    print("Expected Ad Style: Cinematic, premium, sophisticated, quality-focused")
    print(f"Mode: {mode.upper()} | Video Generation: {'ON' if enable_video_generation else 'OFF'}\n")

    orchestrator = AdGeniusOrchestrator(
        mode=mode,
        enable_video_generation=enable_video_generation
    )

    result = orchestrator.generate_for_archetype(
        archetype="Quality Connoisseur",
        preferences={
            "min_rating": 4.5,
            "genre": "Comedy",
            "trend_sensitivity": "low",
            "recent_watches": [
                "The Infinite Inbox",  # 4.8 stars
                "The Purr-fect Presentation"  # 4.7 stars
            ]
        },
        output_format="text"
    )

    print(result)
    return result

def batch_use_case_comparison(enable_video_generation=False, mode="graph"):
    """
    Bonus: Generate ads for all four archetypes in batch mode.
    """
    print_separator("BONUS: Batch Generation for All Archetypes")

    print("Generating ads for 4 different user profiles simultaneously...")
    print(f"Mode: {mode.upper()} | Video Generation: {'ON' if enable_video_generation else 'OFF'}\n")

    orchestrator = AdGeniusOrchestrator(
        mode=mode,
        enable_video_generation=enable_video_generation
    )

    users_data = [
        {
            "user_id": "cat_comedy_fan",
            "viewing_history": ["The Purr-fect Presentation", "Stapler Standoff"]
        },
        {
            "user_id": "trend_chaser",
            "viewing_history": ["The Infinite Inbox", "Parking Perfection"]
        },
        {
            "user_id": "genre_hopper",
            "viewing_history": ["The Void Stares Back", "The Purr-fect Presentation", "Parking Perfection"]
        },
        {
            "user_id": "rating_snob",
            "viewing_history": ["The Infinite Inbox", "The Purr-fect Presentation"]
        }
    ]

    results = orchestrator.batch_generate(users_data, output_format="text")
    print(results)
    return results

def run_all_use_cases():
    """Run all use case demonstrations."""
    print("\n" + "█" * 80)
    print("█" + " " * 78 + "█")
    print("█" + "  AdGenius: Complete Use Case Demonstrations".center(78) + "█")
    print("█" + " " * 78 + "█")
    print("█" * 80)

    results = {}

    # Run each use case
    results["use_case_1"] = use_case_1_cat_comedy_converter()
    input("\nPress Enter to continue to Use Case 2...")

    results["use_case_2"] = use_case_2_trend_chaser()
    input("\nPress Enter to continue to Use Case 3...")

    results["use_case_3"] = use_case_3_genre_hopper()
    input("\nPress Enter to continue to Use Case 4...")

    results["use_case_4"] = use_case_4_rating_snob()
    input("\nPress Enter to continue to Batch Demo...")

    results["batch"] = batch_use_case_comparison()

    print_separator("All Use Cases Complete!")
    print("\nSummary:")
    print("✓ Use Case 1: Cat Comedy Converter - Generated")
    print("✓ Use Case 2: Trend Chaser - Generated")
    print("✓ Use Case 3: Genre Hopper - Generated")
    print("✓ Use Case 4: Rating Snob - Generated")
    print("✓ Batch Processing - Completed")
    print("\nAdGenius is ready for production!")

    return results

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Run AdGenius use case demonstrations"
    )
    parser.add_argument(
        "--use-case",
        type=int,
        choices=[1, 2, 3, 4],
        help="Run a specific use case (1-4)"
    )
    parser.add_argument(
        "--batch",
        action="store_true",
        help="Run batch generation demo"
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Run all use cases sequentially"
    )
    parser.add_argument(
        "--generate-videos",
        action="store_true",
        help="Enable video generation with Wavespeed AI (requires WAVESPEED_API_KEY)"
    )
    parser.add_argument(
        "--mode",
        type=str,
        choices=["swarm", "graph"],
        default=None,
        help="Orchestration mode (swarm or graph). Overrides default per use case."
    )

    args = parser.parse_args()

    # Check video generation setup
    if args.generate_videos:
        if not os.environ.get("WAVESPEED_API_KEY"):
            print("\n" + "=" * 80)
            print("ERROR: WAVESPEED_API_KEY environment variable not set")
            print("=" * 80)
            print("\nTo enable video generation, set your Wavespeed API key:")
            print("  export WAVESPEED_API_KEY='your-api-key-here'")
            print("\nRunning in prompt-only mode instead...")
            print("=" * 80 + "\n")
            args.generate_videos = False
        else:
            print("\n" + "=" * 80)
            print("VIDEO GENERATION ENABLED")
            print("=" * 80)
            print("Videos will be generated using Wavespeed AI (Alibaba Wan 2.5)")
            print("This may take longer than prompt-only mode.")
            print("=" * 80 + "\n")

    # Determine mode for each use case
    mode_map = {
        1: args.mode or "swarm",
        2: args.mode or "graph",
        3: args.mode or "swarm",
        4: args.mode or "graph"
    }

    if args.use_case == 1:
        use_case_1_cat_comedy_converter(
            enable_video_generation=args.generate_videos,
            mode=mode_map[1]
        )
    elif args.use_case == 2:
        use_case_2_trend_chaser(
            enable_video_generation=args.generate_videos,
            mode=mode_map[2]
        )
    elif args.use_case == 3:
        use_case_3_genre_hopper(
            enable_video_generation=args.generate_videos,
            mode=mode_map[3]
        )
    elif args.use_case == 4:
        use_case_4_rating_snob(
            enable_video_generation=args.generate_videos,
            mode=mode_map[4]
        )
    elif args.batch:
        batch_use_case_comparison(
            enable_video_generation=args.generate_videos,
            mode=args.mode or "graph"
        )
    elif args.all or len(sys.argv) == 1:
        run_all_use_cases()
    else:
        parser.print_help()
