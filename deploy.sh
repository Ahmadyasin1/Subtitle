#!/bin/bash

# Subtitle Generator Deployment Script
# This script sets up the Django application for production deployment

set -e

echo "🚀 Starting Subtitle Generator Deployment..."

# Check if Python 3.11+ is available
if ! command -v python3.11 &> /dev/null; then
    echo "❌ Python 3.11+ is required but not found"
    exit 1
fi

# Check if FFmpeg is available
if ! command -v ffmpeg &> /dev/null; then
    echo "❌ FFmpeg is required but not found"
    echo "Please install FFmpeg first:"
    echo "  Ubuntu/Debian: sudo apt install ffmpeg"
    echo "  macOS: brew install ffmpeg"
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Check for environment variables
if [ -z "$OPENAI_API_KEY" ]; then
    echo "⚠️  Warning: OPENAI_API_KEY environment variable not set"
    echo "Translation features will not work without this key"
fi

# Run database migrations
echo "🗄️  Running database migrations..."
python manage.py makemigrations
python manage.py migrate

# Collect static files (for production)
echo "📁 Collecting static files..."
python manage.py collectstatic --noinput

# Create media directories
echo "📂 Creating media directories..."
mkdir -p media/uploads media/transcripts media/subtitles

# Set proper permissions
chmod 755 media
chmod 755 media/uploads media/transcripts media/subtitles

# Test the application
echo "🧪 Testing application..."
python manage.py check

echo "✅ Deployment completed successfully!"
echo ""
echo "🌟 Next steps:"
echo "1. Set your OpenAI API key: export OPENAI_API_KEY='your-key-here'"
echo "2. For development: python manage.py runserver 0.0.0.0:8000"
echo "3. For production: gunicorn subtitle_app.wsgi:application --bind 0.0.0.0:8000"
echo ""
echo "📖 Visit http://localhost:8000 to access the application"

