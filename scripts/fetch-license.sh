#!/usr/bin/env bash
# scripts/fetch-license.sh
# Replace the LICENSE stub with the canonical Apache 2.0 text.

set -euo pipefail

URL="https://www.apache.org/licenses/LICENSE-2.0.txt"

if command -v curl >/dev/null 2>&1; then
    curl -fsSL "$URL" -o LICENSE
elif command -v wget >/dev/null 2>&1; then
    wget -qO LICENSE "$URL"
else
    echo "Error: neither curl nor wget is available."
    echo "Manually save $URL to LICENSE."
    exit 1
fi

echo "LICENSE updated with canonical Apache 2.0 text."
