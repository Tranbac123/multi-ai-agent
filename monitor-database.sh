#!/bin/bash

echo "📊 Real-time Database Monitor"
echo "============================"
echo "Press Ctrl+C to stop"
echo ""

while true; do
    clear
    echo "🕐 $(date)"
    echo "===================="
    
    # Show current stats
    docker exec postgres-chatdb psql -U postgres -d chatdb -c "
    SELECT 
        'Users' as table_name, COUNT(*) as count FROM users
    UNION ALL
    SELECT 
        'Conversations', COUNT(*) FROM conversations
    UNION ALL
    SELECT 
        'Messages', COUNT(*) FROM messages;" 2>/dev/null
    
    echo ""
    echo "📝 Latest Messages (Last 5):"
    docker exec postgres-chatdb psql -U postgres -d chatdb -c "
    SELECT 
        m.role,
        LEFT(m.content, 40) as content_preview,
        c.title as conversation,
        m.created_at
    FROM messages m
    JOIN conversations c ON m.conversation_id = c.id
    ORDER BY m.created_at DESC
    LIMIT 5;" 2>/dev/null
    
    echo ""
    echo "🔄 Refreshing in 5 seconds... (Ctrl+C to stop)"
    sleep 5
done


