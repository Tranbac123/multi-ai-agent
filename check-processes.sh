#!/bin/bash

echo "🔍 AI Chat Application Status Check"
echo "=================================="
echo ""

# Check AI Chat specific processes
echo "📱 Frontend Processes (React):"
REACT_PROCESSES=$(ps aux | grep -E "react-scripts|node.*chatbot-ui" | grep -v grep)
if [ -z "$REACT_PROCESSES" ]; then
    echo "   ❌ No React frontend processes running"
else
    echo "$REACT_PROCESSES"
fi
echo ""

echo "🔧 Backend Processes (Python/FastAPI):"
BACKEND_PROCESSES=$(ps aux | grep -E "uvicorn.*main|python.*main" | grep -v grep)
if [ -z "$BACKEND_PROCESSES" ]; then
    echo "   ❌ No backend processes running"
else
    echo "$BACKEND_PROCESSES"
fi
echo ""

echo "🐳 Docker Containers:"
DOCKER_CONTAINERS=$(docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}")
if [ "$(docker ps -q)" ]; then
    echo "$DOCKER_CONTAINERS"
else
    echo "   ❌ No Docker containers running"
fi
echo ""

echo "🌐 Port Usage:"
echo "   Port 3002 (Frontend):"
PORT_3002=$(lsof -i :3002 2>/dev/null)
if [ -z "$PORT_3002" ]; then
    echo "      ❌ Not in use"
else
    echo "      ✅ In use:"
    echo "$PORT_3002" | head -5
fi

echo "   Port 8001 (Backend API):"
PORT_8001=$(lsof -i :8001 2>/dev/null)
if [ -z "$PORT_8001" ]; then
    echo "      ❌ Not in use"
else
    echo "      ✅ In use:"
    echo "$PORT_8001" | head -5
fi

echo "   Port 5433 (Database):"
PORT_5433=$(lsof -i :5433 2>/dev/null)
if [ -z "$PORT_5433" ]; then
    echo "      ❌ Not in use"
else
    echo "      ✅ In use:"
    echo "$PORT_5433" | head -5
fi
echo ""

echo "🌍 Service Accessibility:"
echo "   Frontend (http://localhost:3002):"
if curl -s --connect-timeout 2 http://localhost:3002 > /dev/null 2>&1; then
    echo "      ✅ Accessible"
else
    echo "      ❌ Not accessible"
fi

echo "   Backend API (http://localhost:8001/healthz):"
if curl -s --connect-timeout 2 http://localhost:8001/healthz > /dev/null 2>&1; then
    echo "      ✅ Accessible"
else
    echo "      ❌ Not accessible"
fi

echo "   Database (localhost:5433):"
if nc -z localhost 5433 2>/dev/null; then
    echo "      ✅ Accessible"
else
    echo "      ❌ Not accessible"
fi
echo ""

echo "💾 System Resources:"
echo "   CPU Usage (top 5 processes):"
ps aux | sort -nr -k 3 | head -5
echo ""
echo "   Memory Usage (top 5 processes):"
ps aux | sort -nr -k 4 | head -5
echo ""

echo "📊 Summary:"
TOTAL_PROCESSES=$(ps aux | grep -E "(uvicorn|react-scripts|node.*chatbot|docker)" | grep -v grep | wc -l)
DOCKER_COUNT=$(docker ps -q | wc -l)
echo "   Total AI Chat processes: $TOTAL_PROCESSES"
echo "   Docker containers: $DOCKER_COUNT"

if [ "$TOTAL_PROCESSES" -eq 0 ] && [ "$DOCKER_COUNT" -eq 0 ]; then
    echo "   🟢 Status: All services stopped"
elif [ "$DOCKER_COUNT" -gt 0 ]; then
    echo "   🟡 Status: Docker services running"
elif [ "$TOTAL_PROCESSES" -gt 0 ]; then
    echo "   🟡 Status: Local services running"
else
    echo "   🔴 Status: Mixed/Unknown"
fi
