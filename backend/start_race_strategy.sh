#!/bin/bash
# Startup script for Race Strategy Planner

echo "🏃 Starting Race Strategy Planner Backend..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -q -r requirements.txt

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  No .env file found!"
    echo "Creating .env template..."
    cat > .env << EOF
# Required: Choose one LLM provider
OPENAI_API_KEY=your_openai_key_here
# OPENROUTER_API_KEY=your_openrouter_key_here
# OPENROUTER_MODEL=openai/gpt-4o-mini

# Optional: Observability
# ARIZE_SPACE_ID=your_space_id
# ARIZE_API_KEY=your_api_key

# Optional: Features
# ENABLE_RAG=1
# TEST_MODE=0
EOF
    echo ""
    echo "⚠️  Please edit backend/.env and add your API keys!"
    echo ""
    exit 1
fi

echo ""
echo "✓ Environment ready!"
echo ""
echo "Starting server on http://localhost:8001"
echo "API Docs: http://localhost:8001/docs"
echo ""

# Start the server
python race_strategy_main.py


