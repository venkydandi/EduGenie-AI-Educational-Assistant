# Use standard lightweight Python base image
FROM python:3.10-slim

# Prevent Python from writing pyc files and buffering stdout/stderr
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set the working directory in container
WORKDIR /app

# Install system dependencies (build-essential for compiling libraries if needed)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements file first to utilize Docker build cache
COPY requirements.txt .

# Install dependencies. Use CPU-only torch to keep image size small if deployment system lacks GPU
RUN pip install --no-cache-dir -r requirements.txt

# Copy all project source code files
COPY . .

# Expose port FastAPI runs on
EXPOSE 8000

# Start server using uvicorn
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
