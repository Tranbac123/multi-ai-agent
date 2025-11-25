#!/usr/bin/env bash
set -e
export $(grep -v '^#' .env | xargs)
alembic upgrade head
