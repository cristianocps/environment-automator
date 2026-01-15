# Cloud PC Setup

A SaaS platform for automated software installation and environment configuration across Windows, Linux, and macOS.

## Overview

Cloud PC Setup allows users to:
- Select software packages via a web interface
- Configure dotfiles, environment variables, and shell aliases
- Run automated installation scripts on new PCs
- Monitor installation progress in real-time

## Tech Stack

- **Backend**: Python/FastAPI + PostgreSQL
- **Frontend**: Vue.js
- **Scripts**: PowerShell (Windows) + Bash (Linux/macOS)
- **Authentication**: OAuth 2.0 (GitHub/Google)

## Project Structure

```
cloud-pc-setup/
├── backend/          # FastAPI backend
├── frontend/         # Vue.js frontend
└── scripts/          # Installation scripts
```

## Getting Started

### Prerequisites

- Python 3.9+
- Node.js 16+
- PostgreSQL 13+
- Docker & Docker Compose (optional)

### Local Development

1. Clone the repository:
```bash
git clone <repository-url>
cd cloud-pc-setup
```

2. Set up the backend:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your configuration
alembic upgrade head
uvicorn app.main:app --reload
```

3. Set up the frontend:
```bash
cd frontend
npm install
cp .env.example .env.local
# Edit .env.local with your configuration
npm run dev
```

4. Using Docker Compose:
```bash
docker-compose up
```

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [API Documentation](docs/API.md)
- [Installation Guide](docs/INSTALLATION.md)
- [Development Guide](docs/DEVELOPMENT.md)

## License

MIT License - See LICENSE file for details
