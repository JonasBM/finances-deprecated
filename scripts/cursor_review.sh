#!/bin/bash
set -e

# Function to display help message
show_help() {
    echo "Cursor Django PR Review Tool"
    echo "Uses Cursor with Django rules to assist in reviewing PRs"
    echo ""
    echo "Usage: $0 <PR_NUMBER>"
    echo ""
    echo "Options:"
    echo "  -h, --help       Show this help message"
    echo ""
    echo "Examples:"
    echo "  $0 123           # Review PR #123 with Cursor and Django rules"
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

# Check if PR exists
if ! gh pr view "$PR_NUMBER" &> /dev/null; then
    echo "Error: PR #$PR_NUMBER does not exist or you don't have access to it."
    exit 1
fi

# Create workspace directory for the PR review
REVIEW_DIR="$(mktemp -d -t "pr-${PR_NUMBER}-review-XXXXXX")"
echo "📂 Creating review workspace at $REVIEW_DIR"

# Checkout the PR
echo "📥 Checking out PR #$PR_NUMBER..."
gh pr checkout "$PR_NUMBER"

# Get the list of changed files
echo "🔍 Finding changed files..."
CHANGED_FILES="$(gh pr diff --name-only "$PR_NUMBER")"

# Filter to just Python and HTML files
PY_HTML_FILES="$(echo "$CHANGED_FILES" | grep -E '\.py$|\.html$' || true)"

if [ -z "$PY_HTML_FILES" ]; then
    echo "⚠️ No Python or HTML files found in this PR."
    echo "Changed files:"
    echo "$CHANGED_FILES"
    exit 0
fi

# Create a Cursor rules configuration file
mkdir -p "$REVIEW_DIR/.cursor/rules"
echo "📝 Setting up Cursor rules..."

# Copy the Django rules to the review workspace
cp .cursor/rules/django-project.mdc "$REVIEW_DIR/.cursor/rules/"
cp .cursor/rules/django-code-review.mdc "$REVIEW_DIR/.cursor/rules/"

# Create a cursor settings file to auto-apply rules
cat > "$REVIEW_DIR/.cursor-settings.json" << EOF
{
  "ruleBindings": [
    {
      "pattern": "**/*.py",
      "rules": ["django-project", "django-code-review"]
    },
    {
      "pattern": "**/*.html",
      "rules": ["django-code-review"]
    }
  ]
}
EOF

# Create a review notes file
cat > "$REVIEW_DIR/review_notes.md" << EOF
# PR #$PR_NUMBER Review Notes

## Files to Review:
$(echo "$PY_HTML_FILES" | sed 's/^/- /')

## Concerns to Check:
- Security vulnerabilities (SQL injection, XSS, CSRF risks)
- Performance optimizations (N+1 query issues, inefficient ORM)
- Django best practices (model design, view organization, URL patterns)
- Code maintainability (DRY principles, documentation, style)
- Testing coverage and quality

## How to Add Comments:
\`\`\`bash
# Add comment to specific file:line
./scripts/add_file_comment.sh $PR_NUMBER path/to/file.py 25 "Your comment here"

# Add general review comment:
./scripts/add_review_comment.sh $PR_NUMBER "Your review comment"

# Submit overall review comments:
./scripts/review_pr.sh $PR_NUMBER -c 

# Approve the PR:
./scripts/review_pr.sh $PR_NUMBER -c -a
\`\`\`
EOF

# Copy changed files to the review workspace
echo "📋 Copying changed files to review workspace..."
for file in $PY_HTML_FILES; do
    # Create directory structure
    mkdir -p "$REVIEW_DIR/$(dirname "$file")"
    # Copy the file
    cp "$file" "$REVIEW_DIR/$file"
done

# Open the review workspace in Cursor
echo "🚀 Opening review workspace in Cursor..."
echo "📋 Files to review:"
echo "$PY_HTML_FILES" | sed 's/^/  - /'
echo ""
echo "🔍 Django rules will be automatically applied to these files."
echo "📝 See review_notes.md for guidance and commands."
echo ""
echo "Would you like to open the review workspace in Cursor now? (y/n)"
read -r response
if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    cursor "$REVIEW_DIR"
else
    echo "You can open the workspace later with:"
    echo "cursor \"$REVIEW_DIR\""
fi

echo "✨ Review workspace prepared!"
echo "📂 $REVIEW_DIR" 