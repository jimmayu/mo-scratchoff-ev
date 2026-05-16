#!/bin/bash

PROJECT_DIR="/path/to/mo-scratchoff-ev"
OUTPUT_DIR="/path/to/nginx/html/lottery"

cd "$PROJECT_DIR" || exit 1

# Run the lottery EV analysis
echo "Running mo-scratchoff-ev analysis..."
venv/bin/python main.py --quiet

# Publish the new HTML report
cp lottery_analysis.html "$OUTPUT_DIR/index.html"

echo "Lottery analysis completed and published."
