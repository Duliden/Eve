FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
# build-essential and cmake are needed for llama-cpp-python
RUN apt-get update && apt-get install -y \
    build-essential \
    cmake \
    curl \
    git \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# Install Python dependencies
# Using --no-cache-dir to keep image small
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Expose the Web UI port
EXPOSE 8000

CMD ["python", "main.py"]
