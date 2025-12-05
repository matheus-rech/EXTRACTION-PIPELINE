FROM python:3.10-slim

# Install system dependencies required by opencv and others
RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install MinerU (magic-pdf)
RUN pip install --no-cache-dir magic-pdf[full]

# Expose the API port
EXPOSE 8000

# Start the API
CMD ["mineru", "api", "start", "--port", "8000"]

