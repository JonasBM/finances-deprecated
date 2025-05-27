#!/bin/bash
set -e

# Function to display help message
show_help() {
    echo "Django PR Review Tool"
    echo "Uses GitHub CLI and Cursor rules to review PRs"
    echo ""
    echo "Usage: $0 <PR_NUMBER> [options]"
    echo ""
    echo "Options:"
    echo "  -h, --help       Show this help message"
    echo "  -c, --comments   Enter review comments mode"
    echo "  -a, --approve    Approve the PR after review"
    echo "  -r, --request    Request changes after review"
    echo ""
    echo "Examples:"
    echo "  $0 123           # Checkout PR #123 and prepare for review"
    echo "  $0 123 -c        # Start adding comments to PR #123"
    echo "  $0 123 -a        # Approve PR #123"
    exit 0
}

# Check if GitHub CLI is installed
if ! command -v gh &> /dev/null; then
    echo "Error: GitHub CLI is not installed."
    echo "Please install it with: sudo pacman -S github-cli"
    exit 1
fi

# Check if PR number is provided
if [ $# -eq 0 ] || [[ "$1" == "-h" ]] || [[ "$1" == "--help" ]]; then
    show_help
fi

PR_NUMBER="$1"
shift

# Check if PR exists
if ! gh pr view "$PR_NUMBER" &> /dev/null; then
    echo "Error: PR #$PR_NUMBER does not exist or you don't have access to it."
    exit 1
fi

# Parse options
APPROVE=0
REQUEST_CHANGES=0
ADD_COMMENTS=0

while [[ $# -gt 0 ]]; do
    case "$1" in
        -c|--comments)
            ADD_COMMENTS=1
            shift
            ;;
        -a|--approve)
            APPROVE=1
            shift
            ;;
        -r|--request)
            REQUEST_CHANGES=1
            shift
            ;;
        *)
            echo "Unknown option: $1"
            show_help
            ;;
    esac
done

# Checkout the PR
echo "📥 Checking out PR #$PR_NUMBER..."
gh pr checkout "$PR_NUMBER"

# Get the list of changed files
echo "🔍 Analyzing changed files..."
CHANGED_FILES=$(gh pr diff --name-only "$PR_NUMBER")

# Display summary of changes
echo "📄 Files changed in PR #$PR_NUMBER:"
echo "$CHANGED_FILES" | nl

# Create a temporary file for review comments
REVIEW_FILE="$(mktemp)"
echo "# Review Comments for PR #$PR_NUMBER" > "$REVIEW_FILE"
echo "" >> "$REVIEW_FILE"

# Create a Python file that lists Django concerns
CONCERNS_FILE="$(mktemp --suffix=.py)"
cat << 'EOF' > "$CONCERNS_FILE"
"""
Django PR Review Concerns

Generate this file with:
python concerns.py > review_notes.md
"""

import os
import sys

# Define review categories and concerns
CONCERNS = {
    "Security": [
        "SQL injection vulnerabilities",
        "XSS vulnerabilities",
        "CSRF protection missing",
        "Authentication/authorization issues",
        "Sensitive data exposure",
        "Direct use of user input in queries",
        "Hard-coded credentials or secrets",
    ],
    "Performance": [
        "N+1 query problems",
        "Missing database indexes",
        "Inefficient ORM usage",
        "Missing select_related/prefetch_related",
        "Expensive operations in views",
        "Large data processing in views instead of tasks",
    ],
    "Django Best Practices": [
        "Improper model field types or constraints",
        "Model methods that should be properties",
        "View logic too complex (should be in models)",
        "Non-RESTful URL patterns",
        "Form validation issues",
        "Improper template inheritance",
    ],
    "Code Quality": [
        "Missing docstrings",
        "Overly complex functions/methods",
        "Inconsistent naming conventions",
        "Duplicated code",
        "Poor error handling",
        "Magic numbers or strings",
    ],
    "Testing": [
        "Missing tests for critical functionality",
        "Insufficient test coverage",
        "Brittle tests",
        "Missing edge case tests",
        "Improper test isolation",
    ],
}

def generate_concerns_template():
    """Generate a Markdown template for review concerns."""
    output = "# Django Review Concerns\n\n"
    
    for category, items in CONCERNS.items():
        output += f"## {category}\n\n"
        for item in items:
            output += f"- [ ] {item}\n"
        output += "\n"
    
    return output

if __name__ == "__main__":
    print(generate_concerns_template())
EOF

# Generate review concerns file
echo "🧩 Generating Django review concerns checklist..."
CONCERNS_CHECKLIST="$(mktemp --suffix=.md)"
python "$CONCERNS_FILE" > "$CONCERNS_CHECKLIST"

# If adding comments, prepare review
if [ "$ADD_COMMENTS" -eq 1 ]; then
    echo "✏️ Starting review with comments..."
    # Open the review file in the editor
    $EDITOR "$REVIEW_FILE"
    
    # Open the concerns checklist
    echo "Opening Django concerns checklist for reference..."
    $EDITOR "$CONCERNS_CHECKLIST"
    
    # Check if the review file has content beyond the header
    if [ "$(wc -l < "$REVIEW_FILE")" -gt 2 ]; then
        if [ "$APPROVE" -eq 1 ]; then
            echo "✅ Submitting review with approval..."
            gh pr review "$PR_NUMBER" --approve --body-file "$REVIEW_FILE"
        elif [ "$REQUEST_CHANGES" -eq 1 ]; then
            echo "🔄 Submitting review requesting changes..."
            gh pr review "$PR_NUMBER" --request-changes --body-file "$REVIEW_FILE"
        else
            echo "💬 Submitting review comments..."
            gh pr review "$PR_NUMBER" --comment --body-file "$REVIEW_FILE"
        fi
    else
        echo "❌ Review file is empty. Aborting submission."
    fi
else
    # Just suggest how to use tool for review
    echo ""
    echo "PR #$PR_NUMBER is ready for review. Files are checked out locally."
    echo ""
    echo "To review with Cursor and our Django rules:"
    echo "1. Open the PR files in Cursor"
    echo "2. Apply the Django review rules with @django-project.mdc and @django-code-review.mdc"
    echo "3. Run this script again with -c to add comments"
    echo ""
    echo "Common Django files to check in this PR:"
    echo "$CHANGED_FILES" | grep -E "\.py$|\.html$" | nl
    echo ""
    echo "To start adding comments, run: $0 $PR_NUMBER -c"
fi

# Clean up temporary files
rm -f "$REVIEW_FILE" "$CONCERNS_FILE" "$CONCERNS_CHECKLIST"

echo "✨ Review process complete!" 