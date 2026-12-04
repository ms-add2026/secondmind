#!/usr/bin/env bash
# SecondMind – reproducible local setup
set -euo pipefail

echo "==> Checking Python version..."
python3 --version

echo "==> Creating virtual environment..."
python3 -m venv .venv

echo "==> Activating virtual environment..."
source .venv/bin/activate

echo "==> Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo "==> Setting up .env..."
if [ ! -f .env ]; then
  cp .env.example .env
  echo "    Created .env from .env.example. Edit it with your Ollama config."
fi

echo "==> Running tests..."
pytest tests/ -v

echo ""
echo "==> Setup complete."
echo "    Start the server: uvicorn backend.app.main:app --reload"
echo "    API docs:         http://localhost:8000/docs"
