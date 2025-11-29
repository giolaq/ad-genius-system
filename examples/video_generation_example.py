"""
Video Generation Examples

This module demonstrates how to use the AdGenius system with Nova Reel
video generation to create actual video ads.

Prerequisites:
- Set NOVA_API_KEY environment variable
- Install required packages: pip install openai strands-framework boto3
"""

import os
from main import AdGeniusOrchestrator
from agents.video_generator_agent import generate_videos_from_prompts
from tools.nova_reel_tools import generate_video_from_prompt, batch_generate_videos


def example_1_full_pipeline_with_video():
    """
    Example 1: Complete pipeline from viewing history to generated videos.

    This example shows the full AdGenius workflow including video generation.
    """
    print("=" * 80)
    print("Example 1: Full Pipeline with Video Generation")
    print("=" * 80)

    # Initialize orchestrator with video generation enabled
    orchestrator = AdGeniusOrchestrator(
        mode="graph",  # Use graph for deterministic flow
        enable_video_generation=True  # Enable Nova Reel video generation
    )

    # Generate ads for a user
    result = orchestrator.generate_ads_for_user(
        user_id="demo_user_001",
        viewing_history=[
            "The Purr-fect Presentation",
            "Stapler Standoff",
            "The Infinite Inbox"
        ]
    )

    print("\n" + "=" * 80)
    print("RESULT:")
    print("=" * 80)
    print(result)


def example_2_prompts_only():
    """
    Example 2: Generate prompts without videos.

    Useful for reviewing prompts before committing to video generation.
    """
    print("\n" + "=" * 80)
    print("Example 2: Prompts Only (No Video Generation)")
    print("=" * 80)

    # Initialize orchestrator WITHOUT video generation
    orchestrator = AdGeniusOrchestrator(
        mode="swarm",
        enable_video_generation=False  # Stop at prompt generation
    )

    result = orchestrator.generate_ads_for_user(
        user_id="demo_user_002",
        viewing_history=[
            "Quantum Quandary",
            "Robot Revolution"
        ]
    )

    print("\n" + "=" * 80)
    print("RESULT (Prompts Only):")
    print("=" * 80)
    print(result)


def example_3_direct_video_generation():
    """
    Example 3: Generate videos directly from prompts.

    This bypasses the full pipeline and generates videos from pre-written prompts.
    """
    print("\n" + "=" * 80)
    print("Example 3: Direct Video Generation from Prompts")
    print("=" * 80)

    # Sample video prompt
    prompt = """
A cinematic 30-second video ad for a premium sci-fi series.

Opening (0-5s): Sweeping shot of a futuristic cityscape at night, neon lights
reflecting off glass buildings. Epic orchestral music begins.

Mid (5-20s): Quick cuts of main characters in dramatic poses - a scientist
examining holographic data, a rebel leader rallying troops, mysterious alien
technology activating. Music builds tension.

Closing (20-30s): Logo reveal with show title "Quantum Quandary" against a
starfield. Text overlay: "Stream Now". Music reaches crescendo.

Style: Cinematic, premium production quality, dark and moody with vibrant
accent colors. 4K resolution, 24fps.
"""

    print("Generating video from prompt...")
    result = generate_video_from_prompt(
        prompt=prompt,
        duration=30,
        fps=24,
        resolution="1920x1080"
    )

    if result["success"]:
        print(f"\n✓ Video generated successfully!")
        print(f"  Video URL: {result['video_url']}")
        print(f"  Video ID: {result['video_id']}")
        print(f"  Metadata: {result['metadata']}")
    else:
        print(f"\n✗ Video generation failed: {result['error']}")


def example_4_batch_video_generation():
    """
    Example 4: Generate multiple videos in batch.

    Efficient way to generate several videos at once.
    """
    print("\n" + "=" * 80)
    print("Example 4: Batch Video Generation")
    print("=" * 80)

    # Multiple prompts with different configurations
    prompts = [
        {
            "id": "ad_variant_a",
            "prompt": "A fast-paced 15-second ad featuring rapid cuts of exciting action scenes from popular shows. Upbeat electronic music.",
            "duration": 15,
            "fps": 30,
            "resolution": "1280x720"
        },
        {
            "id": "ad_variant_b",
            "prompt": "A slow, emotional 30-second ad showing intimate character moments. Soft piano music. Emphasize human connection.",
            "duration": 30,
            "fps": 24,
            "resolution": "1920x1080"
        },
        {
            "id": "ad_variant_c",
            "prompt": "A mysterious 20-second teaser with shadowy figures and cryptic symbols. Dark, suspenseful soundtrack.",
            "duration": 20,
            "fps": 24,
            "resolution": "1280x720"
        }
    ]

    print(f"Generating {len(prompts)} videos in batch...")
    results = batch_generate_videos(prompts)

    print("\n" + "=" * 80)
    print("BATCH RESULTS:")
    print("=" * 80)

    for result in results:
        status = "✓" if result["success"] else "✗"
        print(f"\n{status} {result['prompt_id']}:")
        if result["success"]:
            print(f"  URL: {result['video_url']}")
            print(f"  ID: {result['video_id']}")
        else:
            print(f"  Error: {result['error']}")


def example_5_custom_parameters():
    """
    Example 5: Video generation with custom parameters.

    Demonstrates fine-tuning video generation settings.
    """
    print("\n" + "=" * 80)
    print("Example 5: Custom Video Parameters")
    print("=" * 80)

    configurations = [
        {
            "name": "Premium Cinematic",
            "duration": 45,
            "fps": 24,
            "resolution": "1920x1080",
            "description": "High-quality cinematic ad"
        },
        {
            "name": "Social Media Vertical",
            "duration": 15,
            "fps": 30,
            "resolution": "1080x1920",
            "description": "Vertical format for Instagram/TikTok"
        },
        {
            "name": "4K Premium",
            "duration": 60,
            "fps": 30,
            "resolution": "3840x2160",
            "description": "Ultra high-quality long-form ad"
        }
    ]

    prompt = "A dynamic showcase of premium entertainment content with sleek transitions and modern design."

    print("\nAvailable configurations:")
    for i, config in enumerate(configurations, 1):
        print(f"{i}. {config['name']}: {config['description']}")
        print(f"   {config['duration']}s, {config['fps']}fps, {config['resolution']}")

    # Generate with first configuration as example
    selected = configurations[0]
    print(f"\nGenerating with '{selected['name']}' configuration...")

    result = generate_video_from_prompt(
        prompt=prompt,
        duration=selected["duration"],
        fps=selected["fps"],
        resolution=selected["resolution"],
        seed=42  # For reproducibility
    )

    if result["success"]:
        print(f"\n✓ Video generated!")
        print(f"  URL: {result['video_url']}")
    else:
        print(f"\n✗ Failed: {result['error']}")


def main():
    """
    Run all examples.

    Set RUN_VIDEO_GENERATION=true to actually generate videos.
    Otherwise, only examples 1-2 (without actual video generation) will run.
    """
    # Check if Nova API key is set
    if not os.environ.get("NOVA_API_KEY"):
        print("=" * 80)
        print("WARNING: NOVA_API_KEY environment variable not set")
        print("=" * 80)
        print("\nTo run video generation examples, set your Nova API key:")
        print("  export NOVA_API_KEY='your-api-key-here'")
        print("\nRunning non-video examples only...")
        print("=" * 80)

        # Run examples that don't require video generation
        example_2_prompts_only()
        return

    # Check if user wants to run video generation
    run_video_gen = os.environ.get("RUN_VIDEO_GENERATION", "false").lower() == "true"

    if not run_video_gen:
        print("=" * 80)
        print("Video generation examples disabled")
        print("=" * 80)
        print("\nTo enable video generation examples:")
        print("  export RUN_VIDEO_GENERATION=true")
        print("\nRunning non-video examples only...")
        print("=" * 80)

        example_2_prompts_only()
        return

    # Run all examples with video generation
    print("Running all examples with video generation enabled...\n")

    example_1_full_pipeline_with_video()
    example_2_prompts_only()
    example_3_direct_video_generation()
    example_4_batch_video_generation()
    example_5_custom_parameters()

    print("\n" + "=" * 80)
    print("All examples completed!")
    print("=" * 80)


if __name__ == "__main__":
    main()
