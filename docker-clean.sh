#!/bin/bash

# Grype Scanner Docker Clean Script
set -e

echo "🧹 Cleaning up Grype Scanner Docker resources..."
echo ""
echo "⚠️  Warning: This will remove all containers, volumes, and data!"
read -p "Are you sure? (yes/no): " -r
echo ""

if [[ $REPLY =~ ^[Yy][Ee][Ss]$ ]]; then
    echo "Stopping and removing containers..."
    docker-compose down -v
    
    echo "Removing images..."
    docker-compose down --rmi all
    
    echo ""
    echo "✅ Cleanup complete!"
    echo "To start fresh, run: ./docker-start.sh"
else
    echo "❌ Cleanup cancelled"
fi
