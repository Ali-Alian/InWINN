FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000
# Updates the tables, fills the catalog of a new database, then starts
CMD alembic upgrade head && python scripts/populate_design_data.py && exec uvicorn app.main:app --host 0.0.0.0 --port 8000
