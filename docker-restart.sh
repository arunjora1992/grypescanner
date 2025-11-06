#!/bin/bash

# Grype Scanner Docker Restart Script
set -e

echo "🔄 Restarting Grype Scanner services..."
echo ""

docker-compose restart

echo ""
echo "✅ All services restarted"
echo ""
echo "📊 Service Status:"
docker-compose ps
