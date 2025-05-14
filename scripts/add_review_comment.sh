#!/bin/bash
set -e

# Function to display help message
show_help() {
    echo "Django PR Review Comment Tool"
    echo "Adds a general review comment to a PR"
    echo ""
    echo "Usage: $0 <PR_NUMBER> \"<COMMENT>\""
    echo ""
    echo "Options:"
    echo "  -h, --help       Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 123 \"Great work on this PR! Please address the comments before merging.\""
    exit 0
}

# Check if GitHub CLI is installed
if ! command -v gh &> /dev/null; then
    echo "Error: GitHub CLI is not installed."
    echo "Please install it with: sudo pacman -S github-cli"
    exit 1
fi

# Check if arguments are provided
if [ $# -lt 2 ] || [[ "$1" == "-h" ]] || [[ "$1" == "--help" ]]; then
    show_help
fi

PR_NUMBER="$1"
COMMENT="$2"

# Check if PR exists
if ! gh pr view "$PR_NUMBER" &> /dev/null; then
    echo "Error: PR #$PR_NUMBER does not exist or you don't have access to it."
    exit 1
fi

# Add the comment to the PR
echo "💬 Adding review comment to PR #$PR_NUMBER..."
gh pr comment "$PR_NUMBER" --body "$COMMENT"

echo "✅ Comment added successfully!"
echo "View the PR at: $(gh pr view "$PR_NUMBER" --json url -q .url)" 