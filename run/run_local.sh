#!/bin/bash

# Get the project root directory (one level up from the script's directory)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# Navigate to project root
cd "$PROJECT_ROOT"

# Load environment variables from .env file
if [ -f ".env" ]; then
    echo "Loading environment variables from .env file..."
    export $(grep -v '^#' .env | xargs)
else
    echo "Warning: .env file not found. Please copy .env.example to .env and configure it."
    exit 1
fi

# Virtual environment path
VENV_DIR="$PROJECT_ROOT/.venv"

pip install -r requirements.txt
apt-get update && apt-get install -y --no-install-recommends curl wget
python -m playwright install --with-deps chromium

# Check if LocalStack is running
echo "Checking LocalStack status..."
if ! command -v localstack &> /dev/null; then
    echo "Error: LocalStack CLI not found. Please install LocalStack first:"
    echo "  pip install localstack"
    exit 1
fi

# Check if LocalStack is running
if ! localstack status | grep -q "running"; then
    echo "Error: LocalStack is not running. Please start LocalStack first:"
    echo "  localstack start"
    exit 1
fi

echo "LocalStack is running. Proceeding with setup..."

# Set up DynamoDB tables in LocalStack
echo "Setting up DynamoDB tables in LocalStack..."
"$VENV_DIR/bin/python" "$PROJECT_ROOT/run/local_dynamo_db.py" --setup

if [ $? -eq 0 ]; then
    echo "DynamoDB tables created successfully in LocalStack!"
else
    echo "Error: Failed to create DynamoDB tables in LocalStack. Exiting..."
    exit 1
fi

# Set up S3 bucket in LocalStack
echo "Setting up S3 bucket in LocalStack..."
"$VENV_DIR/bin/python" "$PROJECT_ROOT/run/local_s3.py"

if [ $? -eq 0 ]; then
    echo "S3 bucket setup completed successfully in LocalStack!"
else
    echo "Error: Failed to set up S3 bucket in LocalStack. Exiting..."
    exit 1
fi

echo "Starting application in local environment..."
echo "Host results directory: $HOST_RESULTS_DIR"
echo "LocalStack DynamoDB endpoint: $DYNAMODB_ENDPOINT"
echo "LocalStack S3 endpoint: $S3_ENDPOINT_URL"

# Change to src directory and run the application
cd "$PROJECT_ROOT/src"
"$VENV_DIR/bin/python" -m uvicorn scrape.entrypoints.api:app --host 0.0.0.0 --port 8001 --reload
