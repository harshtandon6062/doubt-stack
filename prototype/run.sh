#!/usr/bin/env bash
# Runs local HTTP server for the Doubt Stack v2 UI Prototype
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PORT=8766

echo "Starting Doubt Stack v2 Prototype server..."
echo "Open in browser: http://localhost:${PORT}/where-questions-appear.html"
echo "Or with a specific variant: http://localhost:${PORT}/where-questions-appear.html?variant=B"
echo "Press Ctrl+C to stop."

cd "$DIR"
python3 -m http.server "$PORT"
