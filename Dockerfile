FROM python:3.11-slim

WORKDIR /app

# Upgrade pip
RUN pip install --upgrade pip

# Install backend dependencies
COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

# Install frontend dependencies
COPY frontend/requirements.txt frontend/requirements.txt
RUN pip install --no-cache-dir -r frontend/requirements.txt

# Copy application code
COPY backend backend
COPY frontend frontend
COPY data data
COPY assets assets

# Expose ports
EXPOSE 8000
EXPOSE 8501

# Start backend + frontend
CMD ["bash", "-c", "\
    uvicorn backend.main:app --host 0.0.0.0 --port 8000 & \
    streamlit run frontend/app.py --server.address=0.0.0.0 --server.port=8501 --server.headless=true \
"]
