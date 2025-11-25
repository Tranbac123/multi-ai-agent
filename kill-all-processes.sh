#!/bin/bash

echo "🛑 Stopping all AI Chat processes..."

# Kill React frontend processes
echo "Stopping React frontend..."
pkill -f "react-scripts start" 2>/dev/null
pkill -f "node.*chatbot-ui" 2>/dev/null

# Kill Python backend processes
echo "Stopping Python backend..."
pkill -f "uvicorn src.main:app" 2>/dev/null
pkill -f "python.*main.py" 2>/dev/null
pkill -f "uvicorn.*main:app" 2>/dev/null

# Kill any remaining Node processes in the project directory
echo "Stopping Node processes..."
pkill -f "node.*multi-ai-agent" 2>/dev/null

# Stop Docker containers
echo "Stopping Docker containers..."
docker-compose -f docker-compose-chat.yml down 2>/dev/null
docker-compose -f docker-compose-simple.yml down 2>/dev/null

# Stop all Docker containers (if needed)
if [ "$(docker ps -q)" ]; then
    echo "Stopping all Docker containers..."
    docker stop $(docker ps -q) 2>/dev/null
fi

# Kill processes by port (if still running)
echo "Killing processes on specific ports..."
lsof -ti:3002 | xargs kill -9 2>/dev/null  # Frontend port
lsof -ti:8001 | xargs kill -9 2>/dev/null  # Backend port
lsof -ti:5433 | xargs kill -9 2>/dev/null  # Database port

# Final check
echo ""
echo "🔍 Checking remaining processes..."
REMAINING=$(ps aux | grep -E "(uvicorn|react-scripts|node.*chatbot)" | grep -v grep)

if [ -z "$REMAINING" ]; then
    echo "✅ All AI Chat processes have been stopped!"
else
    echo "⚠️  Some processes may still be running:"
    echo "$REMAINING"
    echo ""
    echo "You can manually kill them with:"
    echo "kill -9 [PID]"
fi

echo ""
echo "🔍 Docker containers status:"
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

echo ""
echo "✅ Cleanup complete!"
