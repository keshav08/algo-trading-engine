# Python Backend Dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install system dependencies if needed
# RUN apt-get update && apt-get install -y gcc

# Copy requirements
COPY requirements.txt .
# If strict requirements aren't generated yet, we install manually what we used
RUN pip install --no-cache-dir fastapi uvicorn pandas numpy python-dotenv dhanhq requests pydantic

# Copy the entire application code
COPY . .

# Expose the port
EXPOSE 8000

# Run the API
CMD ["python", "api/server.py"]
