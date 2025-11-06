#!/bin/bash

# Grype Scanner Docker Stop Script
set -e

echo "🛑 Stopping Grype Scanner services..."
echo ""

docker-compose stop

echo ""
echo "✅ All services stopped"
echo ""
echo "To start again, run: ./docker-start.sh"
echo "To remove all containers and volumes: docker-compose down -v"
