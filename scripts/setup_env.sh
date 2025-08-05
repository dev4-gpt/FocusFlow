#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}Setting up FocusFlow environment variables...${NC}"

# Create backend .env if it doesn't exist
if [ ! -f "backend/.env" ]; then
    echo -e "${GREEN}Creating backend/.env from example...${NC}"
    cp backend/.env.example backend/.env
    
    # Generate a secure JWT secret
    JWT_SECRET=$(openssl rand -hex 32)
    sed -i '' "s/your_jwt_secret_key_here/$JWT_SECRET/" backend/.env
    
    # Generate a secure session secret
    SESSION_SECRET=$(openssl rand -hex 32)
    sed -i '' "s/your_session_secret/$SESSION_SECRET/" backend/.env
    
    echo -e "${GREEN}Backend .env file created with secure secrets.${NC}
"
else
    echo -e "${YELLOW}Backend .env file already exists.${NC}
"
fi

# Create frontend .env.local if it doesn't exist
if [ ! -f "frontend/.env.local" ]; then
    echo -e "${GREEN}Creating frontend/.env.local from example...${NC}"
    cp frontend/.env.local.example frontend/.env.local
    echo -e "${GREEN}Frontend .env.local file created.${NC}
    
    echo -e "\n${YELLOW}Please update the following files with your actual configuration:${NC}"
    echo "1. backend/.env - Update database and service credentials"
    echo "2. frontend/.env.local - Update API endpoints and feature flags"
    echo -e "\n${YELLOW}After updating, you can start the development servers:${NC}"
    echo "1. Backend: cd backend && uvicorn main:app --reload"
    echo "2. Frontend: cd frontend && npm run dev"
else
    echo -e "${YELLOW}Frontend .env.local file already exists.${NC}"
fi

echo -e "\n${GREEN}Environment setup complete!${NC}"
