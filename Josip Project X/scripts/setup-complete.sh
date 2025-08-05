#!/bin/bash

# Josip Project X - Complete Setup Script
echo "🚀 Setting up Josip Project X with full stack (React + Node.js + Python)..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo -e "${RED}❌ Node.js is not installed. Please install Node.js 18+ first.${NC}"
    exit 1
fi

# Check Node.js version
NODE_VERSION=$(node -v | cut -d'v' -f2 | cut -d'.' -f1)
if [ "$NODE_VERSION" -lt 18 ]; then
    echo -e "${RED}❌ Node.js version 18+ is required. Current version: $(node -v)${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Node.js version: $(node -v)${NC}"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed. Please install Python 3.8+ first.${NC}"
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo -e "${GREEN}✅ Python version: $PYTHON_VERSION${NC}"

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo -e "${RED}❌ pip3 is not installed. Please install pip3 first.${NC}"
    exit 1
fi

echo -e "${GREEN}✅ pip3 is available${NC}"

# Install BMad if not already installed
if ! command -v bmad &> /dev/null; then
    echo -e "${BLUE}📦 Installing BMad...${NC}"
    npm install -g @bmad/method
else
    echo -e "${GREEN}✅ BMad is already installed${NC}"
fi

# Install project dependencies
echo -e "${BLUE}📦 Installing Node.js dependencies...${NC}"
npm run install:all

# Install Python dependencies
echo -e "${BLUE}📦 Installing Python dependencies...${NC}"
cd python-services
pip3 install -r requirements.txt
cd ..

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo -e "${BLUE}🔧 Creating .env file...${NC}"
    cp env.example .env
    echo -e "${GREEN}✅ .env file created. Please edit it with your configuration.${NC}"
else
    echo -e "${GREEN}✅ .env file already exists${NC}"
fi

# Create data directories
echo -e "${BLUE}📁 Creating data directories...${NC}"
mkdir -p python-services/data/input
mkdir -p python-services/data/output
mkdir -p python-services/data/temp

# Copy example documents if they exist
if [ -d "../Josip filer/examples" ]; then
    echo -e "${BLUE}📄 Copying example documents...${NC}"
    cp -r "../Josip filer/examples/"* python-services/data/input/ 2>/dev/null || true
    echo -e "${GREEN}✅ Example documents copied${NC}"
fi

# Test Python services
echo -e "${BLUE}🧪 Testing Python services...${NC}"
cd python-services
python3 -c "import fastapi; print('✅ FastAPI imported successfully')" 2>/dev/null || echo -e "${YELLOW}⚠️  FastAPI test skipped${NC}"
cd ..

echo ""
echo -e "${GREEN}🎉 Setup complete!${NC}"
echo ""
echo -e "${BLUE}📋 Next steps:${NC}"
echo "1. Edit .env file with your configuration"
echo "2. Run 'npm run dev' to start all development servers"
echo "3. Open http://localhost:3000 in your browser"
echo ""
echo -e "${BLUE}📚 Available commands:${NC}"
echo "  npm run dev          - Start all services (React + Node.js + Python)"
echo "  npm run dev:client   - Start only frontend"
echo "  npm run dev:server   - Start only backend"
echo "  npm run dev:python   - Start only Python API"
echo "  npm run build        - Build for production"
echo "  npm run test         - Run tests"
echo "  npm run lint         - Lint code"
echo ""
echo -e "${BLUE}🌐 Services:${NC}"
echo "  Frontend:     http://localhost:3000"
echo "  Backend API:  http://localhost:5000"
echo "  Python API:   http://localhost:8000"
echo "  API Docs:     http://localhost:8000/docs"
echo ""
echo -e "${BLUE}📊 API Endpoints:${NC}"
echo "  Health check: http://localhost:5000/api/health"
echo "  Projects API: http://localhost:5000/api/projects"
echo "  Users API:    http://localhost:5000/api/users"
echo "  Python API:   http://localhost:8000/suppliers/"
echo ""
echo -e "${BLUE}🔧 Python Services:${NC}"
echo "  Document Processing: Upload and process supplier documents"
echo "  Supplier Support: Essity, Norgesplaster, Stryker"
echo "  Output Format: XML files"
echo ""
echo -e "${GREEN}Happy coding! 🚀${NC}" 