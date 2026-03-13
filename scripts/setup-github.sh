#!/bin/bash
# Setup GitHub repository

set -e

REPO_NAME="nanobot-whatsapp"
GITHUB_USER="taocaopa"
EMAIL="taocaopa@gmail.com"

echo "Setting up GitHub repository..."
echo "Repository: $GITHUB_USER/$REPO_NAME"
echo "Email: $EMAIL"

# Check if git remote already exists
if git remote get-url origin 2>/dev/null; then
    echo "Remote origin already exists"
else
    echo "Creating GitHub repository via API..."
    echo "Please enter your GitHub Personal Access Token:"
    read -s TOKEN
    
    # Create repo via GitHub API
    curl -X POST \
        -H "Authorization: token $TOKEN" \
        -H "Accept: application/vnd.github.v3+json" \
        https://api.github.com/user/repos \
        -d '{
            "name": "'$REPO_NAME'",
            "description": "WhatsApp AI Assistant based on NanoBot",
            "private": false,
            "auto_init": false
        }'
    
    # Add remote
    git remote add origin "https://$GITHUB_USER:$TOKEN@github.com/$GITHUB_USER/$REPO_NAME.git"
fi

# Push code
echo "Pushing code to GitHub..."
git push -u origin main

echo "✅ Repository setup complete!"
echo "URL: https://github.com/$GITHUB_USER/$REPO_NAME"
