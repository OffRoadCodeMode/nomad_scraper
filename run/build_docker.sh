#!/bin/bash

# Exit immediately if a command exits with a non-zero status.
set -e

# Get the directory where the script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Navigate to the project root directory to ensure correct build context
PROJECT_ROOT="$SCRIPT_DIR/../"
cd "$PROJECT_ROOT"

echo "Building Docker image: scraper-custom ..."

docker build --no-cache -t scraper-custom .

echo "Docker image build complete."
