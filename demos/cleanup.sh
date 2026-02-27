#!/bin/bash
# Removes everything created by demos: the .myvcs repo and temporary .txt files.

echo "🧹 Starting cleanup..."

# Remove repository directory
if [ -d ".myvcs" ]; then
    rm -rf .myvcs
    echo "✅ .myvcs directory deleted"
fi

# Remove all .txt files in project root (e.g. a.txt, b.txt, quick.txt)
if ls *.txt 1> /dev/null 2>&1; then
    rm -f *.txt
    echo "✅ All .txt files deleted"
fi

echo "✅ Cleanup complete – repository and temporary text files removed."
