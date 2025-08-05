#!/bin/bash

# Josip Project X - BMad Setup Script
echo "🚀 Setting up Josip Project X with BMad..."

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 18+ first."
    exit 1
fi

# Check Node.js version
NODE_VERSION=$(node -v | cut -d'v' -f2 | cut -d'.' -f1)
if [ "$NODE_VERSION" -lt 18 ]; then
    echo "❌ Node.js version 18+ is required. Current version: $(node -v)"
    exit 1
fi

echo "✅ Node.js version: $(node -v)"

# Install BMad if not already installed
if ! command -v bmad &> /dev/null; then
    echo "📦 Installing BMad..."
    npm install -g @bmad/method
else
    echo "✅ BMad is already installed"
fi

# Install project dependencies
echo "📦 Installing project dependencies..."
npm run install:all

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "🔧 Creating .env file..."
    cp env.example .env
    echo "✅ .env file created. Please edit it with your configuration."
else
    echo "✅ .env file already exists"
fi

# Create data directory for database
mkdir -p data

echo ""
echo "🎉 Setup complete!"
echo ""
echo "📋 Next steps:"
echo "1. Edit .env file with your configuration"
echo "2. Run 'npm run dev' to start development servers"
echo "3. Open http://localhost:3000 in your browser"
echo ""
echo "📚 Available commands:"
echo "  npm run dev          - Start both client and server"
echo "  npm run dev:client   - Start only frontend"
echo "  npm run dev:server   - Start only backend"
echo "  npm run build        - Build for production"
echo "  npm run test         - Run tests"
echo "  npm run lint         - Lint code"
echo ""
echo "🌐 API Documentation:"
echo "  Health check: http://localhost:5000/api/health"
echo "  Projects API: http://localhost:5000/api/projects"
echo "  Users API: http://localhost:5000/api/users"
echo ""
echo "Happy coding! 🚀" 