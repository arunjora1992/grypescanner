#!/bin/bash

# Grype Scanner Docker Startup Script
set -e

echo "🐳 Starting Grype Scanner with Docker..."
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Error: Docker is not installed"
    echo "Please install Docker: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "❌ Error: Docker Compose is not installed"
    echo "Please install Docker Compose: https://docs.docker.com/compose/install/"
    exit 1
fi

# Load environment variables
if [ -f .env.docker ]; then
    echo "📄 Loading environment variables from .env.docker"
    export $(cat .env.docker | grep -v '^#' | xargs)
else
    echo "⚠️  Warning: .env.docker not found, using defaults"
fi

echo ""
echo "🏗️  Building Docker images..."
docker-compose build

echo ""
echo "🚀 Starting services..."
docker-compose up -d

echo ""
echo "⏳ Waiting for services to be healthy..."
sleep 10

# Check service status
echo ""
echo "📊 Service Status:"
docker-compose ps

echo ""
echo "✅ Grype Scanner is starting up!"
echo ""
echo "📍 Access Points:"
echo "   Frontend:  http://localhost:3000"
echo "   Backend:   http://localhost:8001"
echo "   API Docs:  http://localhost:8001/docs"
echo "   Kibana:    http://localhost:5601 (optional)"
echo ""
echo "🔐 Default Credentials:"
echo "   Username: admin"
echo "   Password: changeme"
echo ""
echo "📝 Useful Commands:"
echo "   View logs:        docker-compose logs -f"
echo "   Stop services:    docker-compose stop"
echo "   Restart services: docker-compose restart"
echo "   Remove all:       docker-compose down -v"
echo ""
echo "🎉 Setup complete! Open http://localhost:3000 in your browser"
