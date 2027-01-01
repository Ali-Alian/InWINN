FROM python:3.11-slim

WORKDIR /app 

# Installing the dependencis 
COPY requirements.txt . 
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000
CMD alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port 8000
