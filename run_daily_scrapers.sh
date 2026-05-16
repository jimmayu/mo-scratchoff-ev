#!/bin/bash
# Local fallback script — primary deployment is now via GitHub Actions.
# See .github/workflows/deploy-pages.yml for the automated pipeline.

PROJECT_DIR="/mnt/data/docker/code-server/project/mo-scratchoff-ev"
OUTPUT_DIR="/mnt/data/docker/nginx/html/lottery"

cd "$PROJECT_DIR" || exit 1

echo "Running mo-scratchoff-ev analysis..."
venv/bin/python main.py --quiet

cp lottery_analysis.html "$OUTPUT_DIR/index.html"

echo "Lottery analysis completed and published to nginx."
