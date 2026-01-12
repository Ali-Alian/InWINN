# Quick Start Guide

## Prerequisites
- Docker and Docker Compose installed
- Git (optional, for cloning)

## Steps to Run

1. **Navigate to the project directory:**
   ```bash
   cd InWInn
   ```

2. **Start all services:**
   ```bash
   docker-compose up -d
   ```

3. **Wait for services to be ready** (about 30 seconds)

4. **Initialize the database with default data:**
   ```bash
   docker-compose exec backend python scripts/init_db.py
   ```

5. **Access the application:**
   - **Frontend:** http://localhost:3000
   - **Backend API:** http://localhost:8000
   - **API Documentation:** http://localhost:8000/docs

## First Steps

1. **Register a new account:**
   - Go to http://localhost:3000
   - Click "Register here"
   - Fill in the registration form
   - Accept terms and conditions

2. **Login:**
   - Use your email and password to login

3. **Create your first door design:**
   - Click "New Project" on the dashboard
   - Use the design panel on the right to customize:
     - Wood type
     - Door color
     - Door dimensions
     - Frame settings
   - The 3D preview updates in real-time
   - Click "Save Project" to save your design

4. **Export your design:**
   - After saving, click "Export glTF" to download the 3D model

## Creating an Admin User

To create an admin user for managing resources:

```bash
docker-compose exec backend python scripts/create_admin.py
```

Follow the prompts to enter email, password, and full name.

## Troubleshooting

### Services won't start
- Check if ports 3000, 8000, and 5432 are available
- Check Docker logs: `docker-compose logs`

### Database connection errors
- Wait a bit longer for PostgreSQL to initialize
- Check: `docker-compose ps` to see service status

### Frontend can't connect to backend
- Verify backend is running: http://localhost:8000/docs
- Check browser console for CORS errors
- Ensure `VITE_API_URL` is set correctly in frontend

### 3D model not loading
- Check that the door model exists at `Design/3D model/door_gltF/door.gltf`
- Check browser console for loading errors
- Verify the backend is serving static files correctly

## Stopping the Application

```bash
docker-compose down
```

To remove all data (including database):
```bash
docker-compose down -v
```



{
  "name": "string",
  "model_url": "string"
}