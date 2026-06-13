# DevOps Expert AI Chatbot — Gradio web UI
# Build:  docker build -t devops-chatbot .
# Run:    docker run --rm -p 5000:5000 \
#             -e OLLAMA_HOST=http://host.docker.internal:11434 \
#             --add-host=host.docker.internal:host-gateway \
#             devops-chatbot
#
# The app talks to an Ollama server. Ollama is expected to run on the HOST
# machine (not inside this image), so we point the client at it via OLLAMA_HOST.

FROM python:3.12-slim-bookworm

# Apply the latest OS security patches to fix base-image vulnerabilities.
RUN apt-get update \
    && apt-get upgrade -y \
    && rm -rf /var/lib/apt/lists/*

# Don't write .pyc files; flush stdout/stderr immediately for live logs.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=5000 \
    SERVER_NAME=0.0.0.0 \
    GRADIO_SERVER_NAME=0.0.0.0 \
    GRADIO_SERVER_PORT=5000 \
    OLLAMA_HOST=http://host.docker.internal:11434

WORKDIR /app

# Install Python dependencies first to leverage Docker layer caching.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code.
COPY app.py .

EXPOSE 5000

CMD ["python", "app.py"]
