# Dockerfile for Bamboo - Co-opBank AI Assistant (Optimized)
FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Install only essential system dependencies
RUN apt-get update && apt-get install -y \
    ffmpeg \
    libsndfile1 \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Copy requirements first for better caching
COPY requirements.txt .

# Upgrade pip first (cached layer)
# Use BuildKit cache mount for pip packages (reuses downloaded packages between builds)
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --no-cache-dir --upgrade pip

# Install PyTorch separately for better caching (large packages ~500MB)
# Cache mount ensures PyTorch wheels are reused if already downloaded
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --no-cache-dir torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# Install other Python dependencies (cached if requirements.txt unchanged)
# Cache mount reuses downloaded packages from previous builds
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --no-cache-dir -r requirements.txt

# Copy only necessary application code (excluding large data files)
COPY main.py .
COPY config.py .
COPY controllers/ controllers/
COPY models/ models/
COPY routes/ routes/
COPY services/ services/
COPY utils/ utils/
COPY templates/ templates/
COPY static/img/ static/img/
COPY embeddings/ embeddings/
COPY database/ database/       
COPY static/audio/ static/audio/ 
COPY static/pictures static/pictures

# Create necessary directories for runtime
RUN mkdir -p static/audio/cache \
    && mkdir -p embeddings/chroma_db \
    && mkdir -p database

# Expose port
EXPOSE 5000

# Environment variables
ENV FLASK_APP=main.py
ENV PYTHONUNBUFFERED=1
ENV PATH=/root/.local/bin:$PATH

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:5000/api/config', timeout=5)"

# Run the application
CMD ["python", "main.py"]





