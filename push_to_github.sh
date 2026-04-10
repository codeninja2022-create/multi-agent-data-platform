#!/bin/bash
# ─────────────────────────────────────────────────────────────────────────────
#  push_to_github.sh
#  Run this once from the project root to create the repo and push all code.
#
#  Prerequisites:
#    1. GitHub CLI installed:  https://cli.github.com
#       brew install gh   /   winget install GitHub.cli   /   sudo apt install gh
#    2. Authenticated:  gh auth login
#
#  Usage:
#    chmod +x push_to_github.sh
#    ./push_to_github.sh
# ─────────────────────────────────────────────────────────────────────────────

set -e  # exit on any error

REPO_NAME="multi-agent-data-platform"
DESCRIPTION="Multi-agent AI system with LangGraph, Claude, and MCP — supervisor orchestration, A2A handoffs, custom MCP server"
VISIBILITY="public"   # change to "private" if you prefer

echo ""
echo "═══════════════════════════════════════════════════════════"
echo "  Pushing $REPO_NAME to GitHub"
echo "═══════════════════════════════════════════════════════════"
echo ""

# ── 1. Check gh is installed ──────────────────────────────────────────────
if ! command -v gh &> /dev/null; then
  echo "❌  GitHub CLI (gh) not found."
  echo "    Install it from https://cli.github.com then run: gh auth login"
  exit 1
fi

# ── 2. Check authenticated ────────────────────────────────────────────────
if ! gh auth status &> /dev/null; then
  echo "❌  Not logged in to GitHub CLI."
  echo "    Run: gh auth login"
  exit 1
fi

# ── 3. Init git if needed ─────────────────────────────────────────────────
if [ ! -d ".git" ]; then
  echo "→ Initialising git repository..."
  git init
  git branch -M main
fi

# ── 4. Stage all files ────────────────────────────────────────────────────
echo "→ Staging files..."
git add .
git commit -m "feat: initial commit — multi-agent data platform

Implements:
- Supervisor agent orchestrating Data Analyst, Enrichment, Report agents
- A2A (Agent-to-Agent) handoffs via LangGraph Command pattern
- Custom MCP server exposing BigQuery + enrichment tools (stdio transport)
- Shared PipelineState with Pydantic v2 schema
- Streaming and batch execution modes
- Mock tools with production swap instructions

Stack: LangGraph · Claude (Anthropic) · MCP · Python 3.11"

# ── 5. Create GitHub repo ─────────────────────────────────────────────────
echo "→ Creating GitHub repository: $REPO_NAME..."
gh repo create "$REPO_NAME" \
  --description "$DESCRIPTION" \
  --"$VISIBILITY" \
  --source=. \
  --remote=origin \
  --push

echo ""
echo "✅  Done!"
echo ""

# ── 6. Print the repo URL ─────────────────────────────────────────────────
GITHUB_USER=$(gh api user --jq .login)
REPO_URL="https://github.com/$GITHUB_USER/$REPO_NAME"
echo "   Your repo: $REPO_URL"
echo ""
echo "═══════════════════════════════════════════════════════════"
echo "  Next steps"
echo "═══════════════════════════════════════════════════════════"
echo ""
echo "  1. Add your Anthropic API key:"
echo "     cp .env.example .env && nano .env"
echo ""
echo "  2. Install deps and run:"
echo "     python -m venv .venv && source .venv/bin/activate"
echo "     pip install -r requirements.txt"
echo "     python main.py"
echo ""
echo "  3. Register MCP server with Claude Code:"
echo "     claude mcp add-json data-tools '{"
echo '       "type":"stdio","command":"python",'
echo '       "args":["-m","mcp_servers.data_tools_server"]'
echo "     }'"
echo ""
