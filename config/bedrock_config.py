"""
Bedrock configuration for AdGenius multi-agent system.
"""

import os
import subprocess
from strands.models import BedrockModel


def _load_aws_credentials_from_cli():
    """
    Load AWS credentials from AWS CLI configuration if not already set in environment.

    This ensures that running the app with `uv run python3 web_app.py` works the same
    as running with `./start_web_app.sh`.
    """
    # Check if credentials are already set
    if os.environ.get("AWS_REGION") and os.environ.get("AWS_ACCESS_KEY_ID"):
        return  # Already configured

    try:
        # Try to get region from AWS CLI config
        if not os.environ.get("AWS_REGION"):
            result = subprocess.run(
                ["aws", "configure", "get", "region"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0 and result.stdout.strip():
                os.environ["AWS_REGION"] = result.stdout.strip()
                os.environ["AWS_DEFAULT_REGION"] = result.stdout.strip()

        # Try to get access key from AWS CLI config
        if not os.environ.get("AWS_ACCESS_KEY_ID"):
            result = subprocess.run(
                ["aws", "configure", "get", "aws_access_key_id"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0 and result.stdout.strip():
                os.environ["AWS_ACCESS_KEY_ID"] = result.stdout.strip()

        # Try to get secret key from AWS CLI config
        if not os.environ.get("AWS_SECRET_ACCESS_KEY"):
            result = subprocess.run(
                ["aws", "configure", "get", "aws_secret_access_key"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0 and result.stdout.strip():
                os.environ["AWS_SECRET_ACCESS_KEY"] = result.stdout.strip()

    except (subprocess.TimeoutExpired, FileNotFoundError, Exception):
        # AWS CLI not available or command failed - credentials must be set manually
        pass


# Auto-load AWS credentials when this module is imported
_load_aws_credentials_from_cli()

# Default Bedrock configuration
BEDROCK_REGION = "us-east-1"
# Use inference profile for on-demand throughput (required for Strands)
# Cross-region inference profiles (use these for on-demand):
# - us.anthropic.claude-3-5-sonnet-20241022-v2:0 (Sonnet 3.5 v2)
# - us.anthropic.claude-3-5-sonnet-20240620-v1:0 (Sonnet 3.5 v1)
DEFAULT_MODEL_ID = "us.anthropic.claude-3-5-sonnet-20241022-v2:0"

# Model configurations for different agent types
ANALYTICS_MODEL_CONFIG = {
    "model_id": DEFAULT_MODEL_ID,
    "temperature": 0.3,  # Lower temperature for analytical tasks
    "top_p": 0.8,
    "region_name": BEDROCK_REGION
}

CREATIVE_MODEL_CONFIG = {
    "model_id": DEFAULT_MODEL_ID,
    "temperature": 0.8,  # Higher temperature for creative tasks
    "top_p": 0.9,
    "region_name": BEDROCK_REGION
}

STANDARD_MODEL_CONFIG = {
    "model_id": DEFAULT_MODEL_ID,
    "temperature": 0.5,  # Balanced for general tasks
    "top_p": 0.85,
    "region_name": BEDROCK_REGION
}

def get_analytics_model():
    """Get a Bedrock model optimized for analytical tasks."""
    return BedrockModel(**ANALYTICS_MODEL_CONFIG)

def get_creative_model():
    """Get a Bedrock model optimized for creative tasks."""
    return BedrockModel(**CREATIVE_MODEL_CONFIG)

def get_standard_model():
    """Get a Bedrock model with balanced configuration."""
    return BedrockModel(**STANDARD_MODEL_CONFIG)

# Swarm configuration
SWARM_CONFIG = {
    "max_handoffs": 25,
    "max_iterations": 30,
    "execution_timeout": 900.0,  # 15 minutes
    "node_timeout": 300.0,  # 5 minutes per agent
    "repetitive_handoff_detection_window": 8,
    "repetitive_handoff_min_unique_agents": 3
}

# Graph configuration
GRAPH_CONFIG = {
    "max_node_executions": 15,
    "execution_timeout": 600.0,  # 10 minutes
    "reset_on_revisit": True
}

# Catalog configuration
CATALOG_URL = "https://giolaq.github.io/scrap-tv-feed/catalog.json"
CATALOG_CACHE_TTL = 3600  # 1 hour cache
