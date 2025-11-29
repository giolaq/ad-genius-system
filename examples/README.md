# AdGenius Examples

This directory contains example demonstrations of the AdGenius system showcasing all major use cases.

## Running the Examples

### Run All Use Cases (Interactive)
```bash
# With uv (recommended)
uv run sample_runs.py --all

# Or directly with python
python sample_runs.py --all
```
This will run all four use cases sequentially, pausing between each for review.

### Run Individual Use Cases

#### Use Case 1: The Cat Comedy Converter
```bash
uv run sample_runs.py --use-case 1
```
Demonstrates targeting users who binge-watch specific genre content (cat-themed workplace comedies).

#### Use Case 2: The Trend Chaser
```bash
uv run sample_runs.py --use-case 2
```
Shows how to generate urgent, FOMO-driven ads for users who follow trending content.

#### Use Case 3: The Genre Hopper
```bash
uv run sample_runs.py --use-case 3
```
Creates multi-genre mashup ads for users with diverse viewing tastes.

#### Use Case 4: The Rating Snob
```bash
uv run sample_runs.py --use-case 4
```
Generates premium, quality-focused ads for users who only watch highly-rated content.

### Batch Processing Demo
```bash
uv run sample_runs.py --batch
```
Demonstrates generating ads for multiple user profiles simultaneously.

## Use Case Details

### 1. The Cat Comedy Converter
**Target Audience**: Genre enthusiasts who find a niche they love
**Viewing Pattern**: Multiple shows from Feline-Friendly category
**Ad Strategy**:
- Emotional hook: "More of what you love"
- Visual style: Warm, funny, familiar
- Messaging: "Your next favorite is waiting"
**Expected Output**: 30-second emotional narrative ad featuring workplace cat comedy scenes

### 2. The Trend Chaser
**Target Audience**: Users driven by FOMO and social proof
**Viewing Pattern**: Only watches trending content across categories
**Ad Strategy**:
- Emotional hook: FOMO, urgency, "everyone's watching"
- Visual style: Fast-paced, energetic, trending badges
- Messaging: "Don't miss out", "Join the conversation"
**Expected Output**: 15-second rapid-cut montage with prominent trending indicators

### 3. The Genre Hopper
**Target Audience**: Explorers who enjoy variety and discovery
**Viewing Pattern**: Diverse genres - Sci-Fi, Comedy, Reality, Documentary
**Ad Strategy**:
- Emotional hook: Discovery, variety, "why choose one"
- Visual style: Split-screen or multi-genre mashup
- Messaging: "Explore all your interests", "Something for every mood"
**Expected Output**: 45-second split-screen comparison showing genre diversity

### 4. The Rating Snob
**Target Audience**: Quality-focused viewers with high standards
**Viewing Pattern**: Only 4.5+ star content, ignores trending if not highly rated
**Ad Strategy**:
- Emotional hook: Excellence, sophistication, critical acclaim
- Visual style: Cinematic, premium, elegant
- Messaging: "4.8 stars for a reason", "Excellence recognizes excellence"
**Expected Output**: 30-second premium cinematic teaser with quality indicators

## Output Format

Each use case generates:
1. **Viewer Persona**: Detailed psychological profile
2. **Content Recommendations**: Top 3 matches with affinity scores
3. **Creative Concepts**: Strategic ad concepts aligned with persona
4. **Video Prompts**: Production-ready prompts for video generation tools
5. **A/B Test Variants**: 2-3 variants for optimization testing

## Customization

You can modify the examples by:
- Changing viewing history to test different patterns
- Adjusting archetype parameters in `generate_for_archetype()`
- Switching between Swarm and Graph modes
- Adding custom preferences and constraints

## Integration

These examples show how to integrate AdGenius into your application:

```python
from main import AdGeniusOrchestrator

# Initialize
orchestrator = AdGeniusOrchestrator(mode="swarm")

# Generate for a user
result = orchestrator.generate_ads_for_user(
    user_id="your_user_id",
    viewing_history=["Title 1", "Title 2", "Title 3"]
)

# Parse and use the result
import json
campaign = json.loads(result)
# Send prompts to video generation API
```
