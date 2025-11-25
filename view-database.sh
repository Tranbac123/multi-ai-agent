#!/bin/bash

echo "🗄️ PostgreSQL Database Viewer"
echo "============================="
echo ""

# Check if PostgreSQL is running
if ! docker ps | grep -q postgres-chatdb; then
    echo "❌ PostgreSQL container is not running!"
    echo "Start it with: docker-compose -f docker-compose-chat.yml up -d postgres"
    exit 1
fi

echo "✅ PostgreSQL is running"
echo ""

# Function to run SQL queries
run_query() {
    local query="$1"
    local description="$2"
    
    echo "📊 $description"
    echo "Query: $query"
    echo "----------------------------------------"
    docker exec postgres-chatdb psql -U postgres -d chatdb -c "$query" 2>/dev/null || echo "❌ Query failed"
    echo ""
}

# Show database info
echo "🔍 Database Information:"
run_query "\l" "List all databases"

echo "📋 Tables in chatdb database:"
run_query "\dt" "List all tables"

echo "👥 Users table:"
run_query "SELECT * FROM users ORDER BY created_at DESC LIMIT 10;" "Recent users"

echo "💬 Conversations table:"
run_query "SELECT id, user_id, title, created_at, updated_at FROM conversations ORDER BY updated_at DESC LIMIT 10;" "Recent conversations"

echo "📝 Messages table:"
run_query "SELECT id, conversation_id, role, LEFT(content, 50) as content_preview, created_at FROM messages ORDER BY created_at DESC LIMIT 10;" "Recent messages"

echo "📊 Database Statistics:"
run_query "SELECT 
    (SELECT COUNT(*) FROM users) as total_users,
    (SELECT COUNT(*) FROM conversations) as total_conversations,
    (SELECT COUNT(*) FROM messages) as total_messages;" "Count statistics"

echo "🔗 Conversation with Messages (Latest):"
run_query "SELECT 
    c.title as conversation_title,
    c.created_at as conversation_created,
    m.role,
    LEFT(m.content, 100) as message_preview,
    m.created_at as message_created
FROM conversations c 
LEFT JOIN messages m ON c.id = m.conversation_id 
ORDER BY c.updated_at DESC, m.created_at ASC 
LIMIT 20;" "Latest conversation with messages"

echo "✅ Database view complete!"
echo ""
echo "💡 To run custom queries:"
echo "   docker exec -it postgres-chatdb psql -U postgres -d chatdb"
echo ""
echo "💡 To connect with external tools:"
echo "   Host: localhost"
echo "   Port: 5433"
echo "   Database: chatdb"
echo "   Username: postgres"
echo "   Password: postgres"


