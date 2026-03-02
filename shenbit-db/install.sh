#!/bin/bash
# Install script for shenbit-db
# Copy skill to OpenCode config directory

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
TARGET_DIR="$HOME/.config/opencode/skills/shenbit-db"

echo "Installing shenbit-db to $TARGET_DIR..."

# Create target directory
mkdir -p "$TARGET_DIR"

# Copy files
cp -r "$SCRIPT_DIR"/* "$TARGET_DIR/"

echo "Done!"
echo ""
echo "To use:"
echo "  1. Set up your database credentials in config/projects/"
echo "  2. Set environment variables:"
echo "     export DB_DALGDA_MAIN_HOST=your_host"
echo "     export DB_DALGDA_MAIN_USER=your_user"
echo "     export DB_DALGDA_MAIN_PASSWORD=your_password"
echo "  3. Run: python -m scripts tables"
