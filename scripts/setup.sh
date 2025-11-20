#!/bin/bash

echo "=========================================="
echo "AI Ops Circuit Breaker - Setup Script"
echo "=========================================="
echo ""

# Check if uv is installed
echo "Checking for uv..."
if ! command -v uv &> /dev/null; then
    echo "❌ uv is not installed"
    echo ""
    echo "Installing uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    
    if [ $? -ne 0 ]; then
        echo "❌ Failed to install uv"
        echo ""
        echo "Please install uv manually:"
        echo "  curl -LsSf https://astral.sh/uv/install.sh | sh"
        echo ""
        echo "Or visit: https://docs.astral.sh/uv/getting-started/installation/"
        exit 1
    fi
    
    # Source the shell config to make uv available
    export PATH="$HOME/.cargo/bin:$PATH"
fi

echo "✅ uv is installed"
uv --version
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version

if [ $? -ne 0 ]; then
    echo "❌ Python 3 is not installed. Please install Python 3.9 or higher."
    exit 1
fi

echo "✅ Python is installed"
echo ""

# Create virtual environment with uv
echo "Creating virtual environment with uv..."
uv venv

if [ $? -ne 0 ]; then
    echo "❌ Failed to create virtual environment"
    exit 1
fi

echo "✅ Virtual environment created"
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate

# Install dependencies with uv
echo "Installing dependencies with uv..."
uv pip install -e .

if [ $? -ne 0 ]; then
    echo "❌ Failed to install dependencies"
    exit 1
fi

echo "✅ Dependencies installed"
echo ""

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp env_template.txt .env
    echo "✅ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Edit .env and add your Gemini API key!"
    echo "   Get your free API key from: https://aistudio.google.com/app/apikey"
    echo ""
else
    echo "✅ .env file already exists"
    echo ""
fi

echo "=========================================="
echo "✅ Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit .env and add your Gemini API key"
echo "2. Run: source .venv/bin/activate"
echo "3. Run: python app.py"
echo "4. Open: http://localhost:8000"
echo ""
echo "Note: uv created a .venv directory (not venv)"
echo ""
echo "For the demo, see DEMO_SCRIPT.md"
echo ""
