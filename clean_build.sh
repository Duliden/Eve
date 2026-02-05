#!/bin/bash

# Clean AppleDouble metadata files (._*) which cause Docker build errors on external drives
echo "Cleaning AppleDouble files (dot_clean)..."
dot_clean -m .

# Also recursively delete any remaining ._ files just in case
echo "Deleting any residual ._ files..."
find . -name "._*" -delete

# Run Docker Compose build
echo "Starting Docker Compose build..."
docker compose up --build -d

echo "Build complete."
