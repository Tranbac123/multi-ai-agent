FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install additional dependencies for chat history
RUN pip install --no-cache-dir \
    sqlalchemy>=2.0 \
    'psycopg[binary]>=3.2' \
    alembic>=1.12.0

# Copy source code and configuration
COPY src ./src
COPY alembic.ini .
COPY alembic ./alembic
COPY migrate.sh .
COPY run.sh .

# Make scripts executable
RUN chmod +x migrate.sh run.sh

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/healthz', timeout=5)"

# Run migrations and start the application
CMD ["./run.sh"]