#!/usr/bin/env bash
# scripts/init-repo.sh
# One-time repo initialization. Run from the repository root.
#
# Prerequisites:
#   - git installed
#   - gh (GitHub CLI) installed and authenticated
#   - Internet access
#
# Usage:
#   bash scripts/init-repo.sh <github-org-or-user>
#
# Example:
#   bash scripts/init-repo.sh myusername

set -euo pipefail

if [[ $# -lt 1 ]]; then
    echo "Usage: $0 <github-org-or-user>"
    echo ""
    echo "Creates a public GitHub repo named 'archpipe' under the given org/user,"
    echo "initializes git here, and pushes the initial commit."
    exit 1
fi

GH_OWNER="$1"
REPO_NAME="archpipe"

# Sanity checks
if [[ ! -f CLAUDE.md ]] || [[ ! -d docs/adrs ]]; then
    echo "Error: This doesn't look like the ArchPipe starter directory."
    echo "Run this script from the directory containing CLAUDE.md and docs/adrs/."
    exit 1
fi

if ! command -v git >/dev/null 2>&1; then
    echo "Error: git is not installed."
    exit 1
fi

if ! command -v gh >/dev/null 2>&1; then
    echo "Error: gh (GitHub CLI) is not installed. Install from https://cli.github.com/"
    exit 1
fi

if ! gh auth status >/dev/null 2>&1; then
    echo "Error: gh is not authenticated. Run 'gh auth login' first."
    exit 1
fi

# Initialize git
if [[ ! -d .git ]]; then
    git init -b main
    echo "Initialized git repository."
fi

# Create initial commit
git add -A
git commit -m "Initial commit: Phase 0 scaffolding (ADRs, schemas, spike instructions, tool template)" || {
    echo "Nothing to commit, or commit failed. Continuing."
}

# Create GitHub repo
gh repo create "$GH_OWNER/$REPO_NAME" \
    --public \
    --description "AI-assisted hardware architecture development pipeline" \
    --source=. \
    --remote=origin \
    --push

echo ""
echo "================================================================"
echo "Repo created and pushed: https://github.com/$GH_OWNER/$REPO_NAME"
echo "================================================================"
echo ""
echo "Next steps:"
echo "  1. Replace LICENSE with the full Apache 2.0 text."
echo "     (Run scripts/fetch-license.sh, or paste from"
echo "      https://www.apache.org/licenses/LICENSE-2.0.txt)"
echo "  2. Update README.md with your repo's actual GitHub URL."
echo "  3. Read docs/adrs/ to confirm the captured decisions match what we discussed."
echo "  4. cd spikes/spike1-handoff && claude"
echo ""
