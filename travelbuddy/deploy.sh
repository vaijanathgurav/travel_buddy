#!/bin/bash
# Deployment script for Travel Buddy

set -e

echo "🚀 Starting Travel Buddy Deployment..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "❌ .env file not found. Please create it from env.example"
    exit 1
fi

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Run migrations
echo "🗄️  Running database migrations..."
python manage.py migrate --noinput

# Collect static files
echo "📁 Collecting static files..."
python manage.py collectstatic --noinput

# Create superuser if needed (interactive)
echo "👤 Creating superuser (if needed)..."
python manage.py createsuperuser || true

# Load sample data (optional)
read -p "Load sample data? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "📊 Loading sample data..."
    python manage.py load_sample_data || echo "⚠️  Sample data loading failed or already exists"
fi

echo "✅ Deployment complete!"
echo "🌐 Start server with: gunicorn travelbuddy.wsgi:application --bind 0.0.0.0:8000"

