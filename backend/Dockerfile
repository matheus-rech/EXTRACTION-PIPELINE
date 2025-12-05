FROM python:3.11-slim

WORKDIR /app/backend

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Define the command to run the pipeline test
CMD ["python", "test_pipeline.py"]

