#!/bin/bash

echo "🚀 Starting ChatGPT-style AI Chat with Docker..."
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

# Stop any existing containers
echo "🛑 Stopping existing containers..."
docker-compose -f docker-compose-chat.yml down

# Build and start services
echo "🔨 Building and starting services..."
docker-compose -f docker-compose-chat.yml up --build -d

# Wait for services to be healthy
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check service health
echo "🔍 Checking service health..."

# Check PostgreSQL
if docker-compose -f docker-compose-chat.yml ps postgres | grep -q "healthy"; then
    echo "✅ PostgreSQL is healthy"
else
    echo "❌ PostgreSQL is not healthy"
fi

# Check API Gateway
if docker-compose -f docker-compose-chat.yml ps api-gateway | grep -q "healthy"; then
    echo "✅ API Gateway is healthy"
else
    echo "❌ API Gateway is not healthy"
fi

# Check Frontend
if docker-compose -f docker-compose-chat.yml ps chatbot-ui | grep -q "healthy"; then
    echo "✅ Frontend is healthy"
else
    echo "❌ Frontend is not healthy"
fi

echo ""
echo "🎉 Services are starting up!"
echo ""
echo "📱 Frontend (ChatGPT-style UI): http://localhost:3002"
echo "🔧 Backend API: http://localhost:8001"
echo "🗄️  Database: localhost:5433"
echo ""
echo "📋 To view logs: docker-compose -f docker-compose-chat.yml logs -f"
echo "🛑 To stop: docker-compose -f docker-compose-chat.yml down"
echo ""
echo "⏳ Please wait 30-60 seconds for all services to fully initialize..."
