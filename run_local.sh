#!/bin/bash

# MediVault Local Development Setup Script
echo "🏥 Starting MediVault Local Development Environment"
echo "=================================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 16 or higher."
    exit 1
fi

# Function to setup backend
setup_backend() {
    echo "🔧 Setting up Backend..."
    cd backend
    
    # Create virtual environment if it doesn't exist
    if [ ! -d "venv" ]; then
        echo "📦 Creating Python virtual environment..."
        python3 -m venv venv
    fi
    
    # Activate virtual environment
    echo "🔄 Activating virtual environment..."
    source venv/bin/activate
    
    # Install dependencies
    echo "📥 Installing Python dependencies..."
    pip install -r requirements.txt
    
    # Copy .env.example to .env if it doesn't exist
    if [ ! -f ".env" ]; then
        echo "📝 Creating .env file..."
        cp .env.example .env
        echo "⚠️  Please update the .env file with your configuration"
    fi
    
    # Create database and seed data
    echo "🗄️  Setting up database..."
    python manage.py create_db
    python manage.py seed_data
    
    cd ..
}

# Function to setup frontend
setup_frontend() {
    echo "🎨 Setting up Frontend..."
    cd frontend
    
    # Install dependencies
    echo "📥 Installing Node.js dependencies..."
    npm install
    
    # Copy .env.example to .env if it doesn't exist
    if [ ! -f ".env" ]; then
        echo "📝 Creating frontend .env file..."
        cp .env.example .env
    fi
    
    cd ..
}

# Function to start services
start_services() {
    echo "🚀 Starting MediVault Services..."
    
    # Start backend in background
    echo "🔧 Starting Flask backend on http://localhost:5000"
    cd backend
    source venv/bin/activate
    python app.py &
    BACKEND_PID=$!
    cd ..
    
    # Wait a moment for backend to start
    sleep 3
    
    # Start frontend
    echo "🎨 Starting React frontend on http://localhost:3000"
    cd frontend
    npm run dev &
    FRONTEND_PID=$!
    cd ..
    
    echo ""
    echo "✅ MediVault is now running!"
    echo "🌐 Frontend: http://localhost:3000"
    echo "🔧 Backend API: http://localhost:5000"
    echo ""
    echo "📋 Sample Accounts:"
    echo "Doctor Login:"
    echo "  Email: doctor@medivault.com"
    echo "  Password: doctor123"
    echo ""
    echo "Patient Login:"
    echo "  Email: patient@medivault.com"
    echo "  Password: patient123"
    echo ""
    echo "Press Ctrl+C to stop all services"
    
    # Wait for user to stop services
    trap "echo '🛑 Stopping services...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT
    wait
}

# Main execution
case "${1:-start}" in
    "setup")
        setup_backend
        setup_frontend
        echo "✅ Setup complete! Run './run_local.sh start' to start the application."
        ;;
    "start")
        if [ ! -d "backend/venv" ] || [ ! -d "frontend/node_modules" ]; then
            echo "⚠️  Dependencies not installed. Running setup first..."
            setup_backend
            setup_frontend
        fi
        start_services
        ;;
    "backend")
        cd backend
        source venv/bin/activate
        python app.py
        ;;
    "frontend")
        cd frontend
        npm run dev
        ;;
    *)
        echo "Usage: $0 {setup|start|backend|frontend}"
        echo "  setup    - Install dependencies and setup database"
        echo "  start    - Start both backend and frontend (default)"
        echo "  backend  - Start only the backend server"
        echo "  frontend - Start only the frontend server"
        exit 1
        ;;
esac
