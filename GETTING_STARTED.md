# Getting Started with Cloud PC Setup

This guide will help you set up the development environment for Cloud PC Setup.

## Prerequisites

- Python 3.9 or higher
- Node.js 16 or higher
- PostgreSQL 13 or higher
- Docker & Docker Compose (optional, recommended)

## Quick Start with Docker (Recommended)

The easiest way to get started is using Docker Compose:

1. Clone the repository:
```bash
git clone <repository-url>
cd cloud-pc-setup
```

2. Set up environment files:
```bash
# Backend
cp backend/.env.example backend/.env

# Frontend
cp frontend/.env.example frontend/.env.local
```

3. Start all services:
```bash
docker-compose up
```

This will start:
- PostgreSQL database on port 5432
- Backend API on http://localhost:8000
- Frontend on http://localhost:5173

4. Access the application:
- Frontend: http://localhost:5173
- API Documentation: http://localhost:8000/api/v1/docs
- API Health Check: http://localhost:8000/health

## Manual Setup (Without Docker)

### 1. Set up PostgreSQL

Install PostgreSQL and create a database:
```bash
createdb cloudpcsetup
```

### 2. Set up Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env and configure DATABASE_URL and OAuth credentials

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload
```

The backend will be available at http://localhost:8000

### 3. Set up Frontend

```bash
cd frontend

# Install dependencies
npm install

# Set up environment
cp .env.example .env.local

# Start development server
npm run dev
```

The frontend will be available at http://localhost:5173

## OAuth Configuration

To enable authentication, you need to set up OAuth apps:

### GitHub OAuth

1. Go to GitHub Settings > Developer settings > OAuth Apps
2. Create a new OAuth App:
   - Application name: Cloud PC Setup (Dev)
   - Homepage URL: http://localhost:5173
   - Authorization callback URL: http://localhost:8000/api/v1/auth/github/callback
3. Copy the Client ID and Client Secret to `backend/.env`:
   ```
   GITHUB_CLIENT_ID=your_client_id
   GITHUB_CLIENT_SECRET=your_client_secret
   ```

### Google OAuth

1. Go to Google Cloud Console > APIs & Services > Credentials
2. Create OAuth 2.0 Client ID:
   - Application type: Web application
   - Authorized redirect URIs: http://localhost:8000/api/v1/auth/google/callback
3. Copy the Client ID and Client Secret to `backend/.env`:
   ```
   GOOGLE_CLIENT_ID=your_client_id
   GOOGLE_CLIENT_SECRET=your_client_secret
   ```

## Development Workflow

### Backend Development

1. The API runs on http://localhost:8000
2. FastAPI auto-reloads on code changes
3. API documentation is auto-generated at /api/v1/docs
4. Create database migrations when you modify models:
   ```bash
   alembic revision --autogenerate -m "Description"
   alembic upgrade head
   ```

### Frontend Development

1. The app runs on http://localhost:5173
2. Vite provides hot module replacement (HMR)
3. Vue DevTools browser extension is recommended
4. API calls are proxied to the backend automatically

### Database Migrations

Create a new migration after modifying models:
```bash
cd backend
alembic revision --autogenerate -m "Add new field to users table"
```

Apply migrations:
```bash
alembic upgrade head
```

Rollback last migration:
```bash
alembic downgrade -1
```

## Project Structure

```
cloud-pc-setup/
├── backend/           # FastAPI backend
│   ├── app/
│   │   ├── api/       # API endpoints
│   │   ├── models/    # SQLAlchemy models
│   │   ├── schemas/   # Pydantic schemas
│   │   ├── services/  # Business logic
│   │   └── utils/     # Utilities
│   └── tests/         # Backend tests
│
├── frontend/          # Vue.js frontend
│   ├── src/
│   │   ├── components/  # Vue components
│   │   ├── views/       # Page components
│   │   ├── services/    # API clients
│   │   └── store/       # Vuex store
│   └── tests/           # Frontend tests
│
└── scripts/           # Installation scripts
    ├── install-windows.ps1
    └── install-unix.sh
```

## Testing

### Backend Tests
```bash
cd backend
pytest
pytest --cov=app tests/  # With coverage
```

### Frontend Tests
```bash
cd frontend
npm run test
npm run test:coverage
```

## Troubleshooting

### Port Already in Use

If ports 5432, 8000, or 5173 are already in use:
- Stop the conflicting service
- Or change the ports in docker-compose.yml and .env files

### Database Connection Error

- Ensure PostgreSQL is running
- Check DATABASE_URL in backend/.env
- Verify database exists: `psql -l | grep cloudpcsetup`

### Frontend Can't Connect to Backend

- Ensure backend is running on port 8000
- Check VITE_API_BASE_URL in frontend/.env.local
- Check CORS settings in backend/app/main.py

### OAuth Redirect Error

- Ensure OAuth redirect URIs match exactly
- Check that OAuth credentials are correct in backend/.env
- Verify FRONTEND_URL in backend/.env matches your frontend URL

## Next Steps

Once you have the development environment running:

1. Review the [Architecture Documentation](docs/ARCHITECTURE.md)
2. Check the [API Documentation](http://localhost:8000/api/v1/docs)
3. Read the [Development Guide](docs/DEVELOPMENT.md)
4. Start implementing features according to the plan

## Need Help?

- Check the README.md in each directory (backend/, frontend/)
- Review the implementation plan at `.claude/plans/whimsical-jumping-eich.md`
- Open an issue on GitHub
