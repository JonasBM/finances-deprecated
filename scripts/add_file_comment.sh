#!/bin/bash
set -e

# Function to display help message
show_help() {
    echo "Django PR File Comment Tool"
    echo "Adds comments to specific files in a PR"
    echo ""
    echo "Usage: $0 <PR_NUMBER> <FILE_PATH> <LINE_NUMBER> \"<COMMENT>\""
    echo ""
    echo "Options:"
    echo "  -h, --help       Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 123 src/ledger/models.py 25 \"Consider adding an index to this field\""
    exit 0
}

# Check if GitHub CLI is installed
if ! command -v gh &> /dev/null; then
    echo "Error: GitHub CLI is not installed."
    echo "Please install it with: sudo pacman -S github-cli"
    exit 1
fi

# Check if arguments are provided
if [ $# -lt 4 ] || [[ "$1" == "-h" ]] || [[ "$1" == "--help" ]]; then
    show_help
fi

PR_NUMBER=$1
FILE_PATH=$2
LINE_NUMBER=$3
COMMENT=$4

# Check if PR exists
if ! gh pr view "$PR_NUMBER" &> /dev/null; then
    echo "Error: PR #$PR_NUMBER does not exist or you don't have access to it."
    exit 1
fi

# Create a review comment
echo "💬 Adding comment to $FILE_PATH:$LINE_NUMBER in PR #$PR_NUMBER..."

# Use the GitHub CLI to add a review comment
# First create a temporary file for the comment
COMMENT_FILE=$(mktemp)
echo "$COMMENT" > "$COMMENT_FILE"

# Add the comment to the PR
gh pr review "$PR_NUMBER" --comment --body "Reviewing file..." \
    --comment-path "$FILE_PATH:$LINE_NUMBER" --body-file "$COMMENT_FILE"

# Clean up
rm -f "$COMMENT_FILE"

echo "✅ Comment added successfully!"
echo "View the PR at: $(gh pr view "$PR_NUMBER" --json url -q .url)" 