#!/bin/bash

# Simple startup script for AdGenius Web App

cd "$(dirname "$0")"

echo "=========================================="
echo "Starting AdGenius Web App"
echo "=========================================="
echo ""

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "ERROR: uv is not installed!"
    echo "Please install it first:"
    echo "  curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
fi

# Install dependencies if needed
if [ ! -d ".venv" ]; then
    echo "Installing dependencies with uv..."
    uv sync --extra web
    echo ""
fi

# Start the web app
echo "Starting web server..."
echo ""
uv run python3 web_app.py

# If it exits, show error
if [ $? -ne 0 ]; then
    echo ""
    echo "=========================================="
    echo "ERROR: Web app failed to start"
    echo "=========================================="
    echo ""
    echo "Common fixes:"
    echo "  1. Install dependencies: uv sync --extra web"
    echo "  2. Check for Python errors above"
    echo "  3. Make sure port 5000 is not already in use"
    exit 1
fi
