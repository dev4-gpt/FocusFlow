# FocusFlow: Soul-Aligned Guidance System

A cosmic guidance system that combines astrological charts, numerology, and ancient wisdom through an AI-powered interface.

## Project Structure

```
focusflow/
├── backend/           # FastAPI application
│   ├── app/          # Application code
│   ├── tests/        # Test files
│   ├── main.py       # FastAPI application entry point
│   └── requirements.txt
├── frontend/         # Next.js application
│   ├── public/       # Static files
│   ├── src/          # Source code
│   └── package.json
└── docs/             # Documentation
```

## Getting Started

### Prerequisites

- Python 3.8+
- Node.js 16+
- npm or yarn
- Supabase account
- Ollama (for local LLM inference)

### Backend Setup

1. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

3. Set up environment variables:
   Create a `.env` file in the backend directory with:
   ```
   DATABASE_URL=your_database_url
   SECRET_KEY=your_secret_key
   ```

4. Run the development server:
   ```bash
   uvicorn main:app --reload
   ```

### Frontend Setup

1. Install dependencies:
   ```bash
   cd frontend
   npm install
   ```

2. Run the development server:
   ```bash
   npm run dev
   ```

## API Documentation

Once the backend server is running, you can access:

- Interactive API docs: http://localhost:8000/docs
- Alternative API docs: http://localhost:8000/redoc

## Development Workflow

1. Create a new branch for your feature/fix
2. Make your changes
3. Write tests for your changes
4. Run tests: `pytest`
5. Commit your changes with a descriptive message
6. Push to the branch and create a pull request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
