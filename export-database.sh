#!/bin/bash

echo "📤 Exporting PostgreSQL Data"
echo "============================"

# Create exports directory
mkdir -p database-exports

# Export all tables to CSV
echo "Exporting users table..."
docker exec postgres-chatdb psql -U postgres -d chatdb -c "
COPY users TO STDOUT WITH CSV HEADER;" > database-exports/users.csv

echo "Exporting conversations table..."
docker exec postgres-chatdb psql -U postgres -d chatdb -c "
COPY conversations TO STDOUT WITH CSV HEADER;" > database-exports/conversations.csv

echo "Exporting messages table..."
docker exec postgres-chatdb psql -U postgres -d chatdb -c "
COPY messages TO STDOUT WITH CSV HEADER;" > database-exports/messages.csv

# Export full database dump
echo "Creating full database backup..."
docker exec postgres-chatdb pg_dump -U postgres chatdb > database-exports/chatdb_backup.sql

echo "✅ Export complete! Files saved in database-exports/"
echo "📁 Files created:"
ls -la database-exports/

echo ""
echo "💡 To restore from backup:"
echo "   docker exec -i postgres-chatdb psql -U postgres -d chatdb < database-exports/chatdb_backup.sql"


