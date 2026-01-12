# Door Designer Web Application

A web application that allows users to design custom doors with 3D visualization, built with FastAPI, Django, React, and Three.js.

## Features

- User authentication (register/login)
- 3D door visualization in a room environment
- Customizable door properties:
  - Wood type selection
  - Door color/texture
  - Door design
  - Door dimensions (width, height, thickness)
  - Frame color
  - Frame design
  - Frame thickness
- Project management (create, save, load projects)
- Export/import glTF models
- Admin panel for managing resources

## Tech Stack

### Backend
- **FastAPI** - REST API
- **Django** - Admin panel
- **SQLAlchemy** - ORM
- **PostgreSQL** - Database
- **JWT** - Authentication

### Frontend
- **React** - UI framework
- **react-three-fiber** - 3D rendering
- **Three.js** - 3D graphics
- **Zustand** - State management
- **Axios** - HTTP client

## Project Structure

```
InWInn/
├── backend/
│   ├── app/
│   │   ├── routers/      # API endpoints
│   │   ├── models.py     # Database models
│   │   ├── schemas.py    # Pydantic schemas
│   │   └── main.py       # FastAPI app
│   └── admin/            # Django admin panel
├── frontend/
│   └── src/
│       ├── components/   # React components
│       ├── pages/        # Page components
│       └── store/        # State management
├── Design/               # Assets (3D models, textures)
└── docker-compose.yml    # Docker configuration
```

## Quick Start

See [QUICKSTART.md](QUICKSTART.md) for a step-by-step guide to get the application running.

## Setup

### Prerequisites
- Docker and Docker Compose
- Node.js 18+ (for local development)
- Python 3.11+ (for local development)

### Running with Docker

1. Clone the repository
2. Copy `.env.example` to `.env` in the backend directory and configure:
   ```bash
   cd backend
   cp .env.example .env
   ```
3. Start all services:
   ```bash
   docker-compose up -d
   ```
4. Access the application:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Local Development

#### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Database Setup

The database will be automatically created when you run Docker Compose. For local development, create a PostgreSQL database and update the `DATABASE_URL` in `.env`.

## Admin Panel

Access the Django admin panel at `/admin/` (when configured). Create a superuser:
```bash
cd backend/admin
python manage.py createsuperuser
```

## API Endpoints

- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login
- `GET /api/auth/me` - Get current user
- `GET /api/projects/` - List user projects
- `POST /api/projects/` - Create project
- `GET /api/woods/` - List wood types
- `GET /api/designs/door` - List door designs
- `GET /api/designs/frame` - List frame designs
- `GET /api/models/` - List 3D models

See full API documentation at `/docs` when the server is running.

## License

MIT







