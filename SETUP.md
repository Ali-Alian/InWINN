# Setup Instructions

## Quick Start with Docker

1. **Start the services:**
   ```bash
   docker-compose up -d
   ```

2. **Initialize the database with default data:**
   ```bash
   docker-compose exec backend python scripts/init_db.py
   ```

3. **Create an admin user (optional):**
   ```bash
   docker-compose exec backend python scripts/create_admin.py
   ```

4. **Access the application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## Local Development Setup

### Backend

1. **Create virtual environment:**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   Create a `.env` file in the `backend` directory:
   ```
   DATABASE_URL=postgresql://postgres:postgres@localhost:5432/door_designer
   SECRET_KEY=your-secret-key-here
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   ASSETS_DIR=./assets
   ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173
   ```

4. **Run database migrations (if using Alembic):**
   ```bash
   alembic upgrade head
   ```

5. **Initialize default data:**
   ```bash
   python scripts/init_db.py
   ```

6. **Start the server:**
   ```bash
   uvicorn app.main:app --reload
   ```

### Frontend

1. **Install dependencies:**
   ```bash
   cd frontend
   npm install
   ```

2. **Start development server:**
   ```bash
   npm run dev
   ```

## Database Setup

The application uses PostgreSQL. When running with Docker, the database is automatically set up. For local development:

1. Install PostgreSQL
2. Create a database:
   ```sql
   CREATE DATABASE door_designer;
   ```
3. Update the `DATABASE_URL` in your `.env` file

## File Structure

- `Design/` - Contains 3D models, textures, and design assets
- `backend/app/` - FastAPI application code
- `backend/admin/` - Django admin panel
- `frontend/src/` - React application code
- `assets/` - Generated assets and exports (created automatically)

## Notes

- The door model is located at `Design/3D model/door_gltF/door.gltf`
- Wood textures are in `Design/Colors/`
- All assets are served statically through the FastAPI backend
- The application stores metadata in PostgreSQL and file paths in the database







