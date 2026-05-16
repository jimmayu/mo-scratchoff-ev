#!/bin/bash

PROJECT_DIR="/mnt/data/docker/code-server/project/mo-scratchoff-ev"
OUTPUT_DIR="/mnt/data/docker/nginx_rosick.com/html/lottery"

cd "$PROJECT_DIR" || exit 1

# Run the lottery EV analysis
echo "Running mo-scratchoff-ev analysis..."
venv/bin/python main.py --quiet

# Publish the new HTML report
cp lottery_analysis.html "$OUTPUT_DIR/index.html"

echo "Lottery analysis completed and published."
