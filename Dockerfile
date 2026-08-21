# Use an official Python runtime as a parent image
FROM python:3.13-slim

# Set the working directory inside the container
WORKDIR /app

# Install system dependencies (needed for compiling certain packages if necessary)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install python dependencies directly to keep it simple
RUN pip install --no-cache-dir \
    sentence-transformers \
    faiss-cpu \
    numpy \
    fastapi \
    uvicorn \
    boto3

# Copy the app files into the container
COPY app.py retriever.py ./

# Create Data directory inside the container (indices will be downloaded here from S3)
RUN mkdir -p Data

# Expose port 8000 for the FastAPI server
EXPOSE 8000

# Run the FastAPI server on container startup
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
