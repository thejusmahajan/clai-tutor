#!/bin/bash

echo "🚀 Starting AI Python Tutor..."

# Check for Python 3
if ! command -v python3 &> /dev/null
then
    echo "Python 3 could not be found. Please install it."
    exit 1
fi

# Create a virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate the virtual environment
source venv/bin/activate

# Install dependencies quietly
pip install -q -r requirements.txt

# Check for .env file and API key
if [ ! -f ".env" ]; then
    echo "❌ ERROR: .env file not found."
    echo "Please create a .env file with your GEMINI_API_KEY."
    exit 1
fi

# Export the variables from the .env file
export $(grep -v '^#' .env | xargs)

if [ -z "$GEMINI_API_KEY" ]; then
    echo "❌ ERROR: GEMINI_API_KEY not set in .env file."
    exit 1
fi

echo "All set. Launching tutorial..."
echo "---------------------------------"
# Run the Python application as a module
python3 -m app

# Deactivate the virtual environment on exit
deactivate
echo "✅ Tutorial finished. Goodbye!"
