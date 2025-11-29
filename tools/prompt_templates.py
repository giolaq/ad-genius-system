"""
Templates and tools for generating video ad prompts.
"""

import json
from typing import Dict, Any
from strands import tool

# Video prompt templates for different ad styles
PROMPT_TEMPLATES = {
    "cinematic_premium": {
        "template": """
{duration}-second premium cinematic video advertisement:

VISUAL STYLE: {visual_style}
OPENING: {opening_scene}
MAIN SEQUENCE: {main_sequence}
TEXT OVERLAYS: {text_overlays}
AUDIO: {audio_description}
PACING: {pacing}
CLOSING: {closing_frame}

TECHNICAL SPECS:
- Aspect Ratio: 16:9
- Resolution: 4K
- Frame Rate: 24fps
- Color Grading: {color_grading}
- Tone: {tone}
""",
        "default_values": {
            "visual_style": "Cinematic, high production value, elegant composition",
            "pacing": "Slow, deliberate, allows scenes to breathe",
            "color_grading": "Rich, saturated, cinematic look",
            "tone": "Sophisticated, premium, aspirational"
        }
    },
    "fast_energetic": {
        "template": """
{duration}-second high-energy video advertisement:

VISUAL STYLE: {visual_style}
OPENING: {opening_scene}
MAIN SEQUENCE: {main_sequence}
TEXT OVERLAYS: {text_overlays}
AUDIO: {audio_description}
PACING: {pacing}
CLOSING: {closing_frame}

TECHNICAL SPECS:
- Aspect Ratio: 16:9
- Resolution: 1080p
- Frame Rate: 30fps
- Editing Style: {editing_style}
- Tone: {tone}
""",
        "default_values": {
            "visual_style": "Dynamic cuts, rapid transitions, kinetic energy",
            "pacing": "Fast-paced, quick cuts every 2-3 seconds",
            "editing_style": "MTV-style, montage-heavy, rhythm-driven",
            "tone": "Energetic, exciting, urgent"
        }
    },
    "emotional_narrative": {
        "template": """
{duration}-second narrative-driven video advertisement:

VISUAL STYLE: {visual_style}
STORY ARC: {story_arc}
OPENING: {opening_scene}
MAIN SEQUENCE: {main_sequence}
EMOTIONAL BEATS: {emotional_beats}
TEXT OVERLAYS: {text_overlays}
AUDIO: {audio_description}
VOICEOVER: {voiceover}
PACING: {pacing}
CLOSING: {closing_frame}

TECHNICAL SPECS:
- Aspect Ratio: 16:9
- Resolution: 1080p
- Frame Rate: 24fps
- Storytelling Approach: {storytelling}
- Tone: {tone}
""",
        "default_values": {
            "visual_style": "Warm, character-focused, intimate",
            "pacing": "Natural, story-driven rhythm",
            "storytelling": "Three-act structure compressed",
            "tone": "Heartfelt, authentic, relatable"
        }
    },
    "split_screen_comparison": {
        "template": """
{duration}-second split-screen comparison video:

VISUAL STYLE: {visual_style}
LAYOUT: {layout_description}
OPENING: {opening_scene}
MAIN SEQUENCE: {main_sequence}
SCREEN DIVISIONS: {screen_divisions}
TEXT OVERLAYS: {text_overlays}
AUDIO: {audio_description}
PACING: {pacing}
CLOSING: {closing_frame}

TECHNICAL SPECS:
- Aspect Ratio: 16:9
- Resolution: 1080p
- Frame Rate: 30fps
- Layout Style: {layout_style}
- Tone: {tone}
""",
        "default_values": {
            "visual_style": "Clean, organized, comparative",
            "pacing": "Synchronized across panels, medium tempo",
            "layout_style": "Symmetrical split or grid, clear divisions",
            "tone": "Informative, engaging, showcasing variety"
        }
    },
    "teaser_mystery": {
        "template": """
{duration}-second mysterious teaser video:

VISUAL STYLE: {visual_style}
OPENING: {opening_scene}
REVEAL STRATEGY: {reveal_strategy}
MAIN SEQUENCE: {main_sequence}
MYSTERY ELEMENTS: {mystery_elements}
TEXT OVERLAYS: {text_overlays}
AUDIO: {audio_description}
PACING: {pacing}
CLOSING: {closing_frame}

TECHNICAL SPECS:
- Aspect Ratio: 16:9
- Resolution: 1080p
- Frame Rate: 24fps
- Reveal Timing: {reveal_timing}
- Tone: {tone}
""",
        "default_values": {
            "visual_style": "Atmospheric, intriguing, partially obscured",
            "pacing": "Building tension, strategic reveals",
            "reveal_timing": "Progressive disclosure, save best for last",
            "tone": "Mysterious, compelling, creates curiosity"
        }
    }
}

@tool
def generate_video_prompt(
    template_name: str,
    duration: int,
    content_title: str,
    content_description: str,
    target_emotion: str,
    custom_parameters: str = "{}"
) -> str:
    """
    Generate a detailed video generation prompt using a template.

    Args:
        template_name: Name of template (cinematic_premium, fast_energetic,
                       emotional_narrative, split_screen_comparison, teaser_mystery)
        duration: Duration in seconds (15, 30, 45, or 60)
        content_title: Title of the content being advertised
        content_description: Brief description of the content
        target_emotion: Primary emotion to evoke (excitement, curiosity, desire, etc.)
        custom_parameters: JSON string with custom values to override template defaults

    Returns:
        JSON string containing the complete video generation prompt.
    """
    try:
        if template_name not in PROMPT_TEMPLATES:
            return json.dumps({
                "error": f"Unknown template: {template_name}",
                "available_templates": list(PROMPT_TEMPLATES.keys())
            })

        template_data = PROMPT_TEMPLATES[template_name]
        template = template_data["template"]
        defaults = template_data["default_values"].copy()

        # Merge custom parameters
        custom = json.loads(custom_parameters) if custom_parameters != "{}" else {}
        defaults.update(custom)

        # Add required fields
        defaults["duration"] = duration
        defaults["content_title"] = content_title
        defaults["target_emotion"] = target_emotion

        # Generate prompt
        prompt = template.format(**defaults)

        result = {
            "template_used": template_name,
            "duration_seconds": duration,
            "content_title": content_title,
            "target_emotion": target_emotion,
            "video_prompt": prompt.strip(),
            "estimated_production_cost": "medium" if duration <= 30 else "high",
            "complexity": "standard"
        }

        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Failed to generate prompt: {str(e)}"})

@tool
def create_custom_video_prompt(
    duration: int,
    content_title: str,
    visual_concept: str,
    audio_concept: str,
    emotional_arc: str,
    technical_requirements: str
) -> str:
    """
    Create a fully custom video generation prompt without using templates.

    Args:
        duration: Duration in seconds
        content_title: Title of the content being advertised
        visual_concept: Detailed visual concept description
        audio_concept: Audio and music description
        emotional_arc: Emotional journey description
        technical_requirements: Technical specs and requirements

    Returns:
        JSON string containing the custom video generation prompt.
    """
    try:
        prompt = f"""
{duration}-second custom video advertisement for "{content_title}":

VISUAL CONCEPT:
{visual_concept}

AUDIO CONCEPT:
{audio_concept}

EMOTIONAL ARC:
{emotional_arc}

TECHNICAL REQUIREMENTS:
{technical_requirements}

PRODUCTION NOTES:
- Ensure smooth transitions between scenes
- Maintain brand consistency throughout
- End with clear call-to-action
- Optimize for both sound-on and sound-off viewing
"""

        result = {
            "type": "custom_prompt",
            "duration_seconds": duration,
            "content_title": content_title,
            "video_prompt": prompt.strip(),
            "is_custom": True
        }

        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Failed to create custom prompt: {str(e)}"})

@tool
def generate_ab_test_variants(base_prompt: str, num_variants: int = 3) -> str:
    """
    Generate A/B test variants of a video prompt.

    Args:
        base_prompt: JSON string containing the base prompt
        num_variants: Number of variants to generate (default 3)

    Returns:
        JSON string with multiple prompt variants for testing.
    """
    try:
        base = json.loads(base_prompt)

        if "error" in base:
            return base_prompt

        variants = [base]  # Include original

        # Define variation strategies
        variations = [
            {
                "name": "Fast-Paced Variant",
                "changes": "Reduce duration by 20%, increase cut frequency, add urgency"
            },
            {
                "name": "Emotional Variant",
                "changes": "Add character focus, slower pacing, emotional music"
            },
            {
                "name": "Direct Variant",
                "changes": "Straightforward messaging, clear benefits, prominent CTA"
            },
            {
                "name": "Artistic Variant",
                "changes": "Stylized visuals, abstract concepts, premium aesthetic"
            },
            {
                "name": "Social Proof Variant",
                "changes": "Add ratings, testimonials, trending indicators"
            }
        ]

        for i in range(min(num_variants - 1, len(variations))):
            variant = base.copy()
            variant["variant_id"] = f"variant_{chr(66 + i)}"  # B, C, D...
            variant["variation_strategy"] = variations[i]["name"]
            variant["changes_from_base"] = variations[i]["changes"]
            variant["video_prompt"] = base.get("video_prompt", "") + f"\n\nVARIATION: {variations[i]['changes']}"
            variants.append(variant)

        result = {
            "base_variant": "variant_A",
            "total_variants": len(variants),
            "variants": variants,
            "testing_recommendation": "Split traffic evenly, measure completion rate and click-through"
        }

        return json.dumps(result, indent=2)
    except Exception as e:
        return json.dumps({"error": f"Failed to generate variants: {str(e)}"})
